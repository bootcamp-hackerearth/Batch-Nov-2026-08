from datetime import date, timedelta
from uuid import uuid4

import pytest

from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash

from pos.central.extensions import db
from pos.central.models import Txn
from pos.central.models.user import User


BASE_URL = "/api/v1/transactions"
VOID_URL = f"{BASE_URL}/{{}}/void"


# ==================================================
# TEST HELPERS
# ==================================================

def create_route_user(
    client,
    role="admin",
    cashier_id=None
):
    user_id = str(uuid4())

    with client.application.app_context():
        user = User(
            user_id=user_id,
            username=f"route_test_{user_id[:8]}",
            password_hash=generate_password_hash("test123"),
            role=role,
            cashier_id=cashier_id,
            is_active=True
        )

        db.session.add(user)
        db.session.commit()

        token = create_access_token(identity=user_id)

    return user_id, {
        "Authorization": f"Bearer {token}"
    }


def route_transaction_payload(status="completed"):
    payload = {
        "store_id": "STORE001",
        "till_id": "TILL001",
        "cashier_id": "CASHIER001",
        "business_date": date.today().isoformat(),
        "offline": False,
        "status": status,
        "lines": [
            {
                "line_no": 1,
                "sku_id": "SKU001",
                "qty": 1,
                "unit_price": "100.00",
                "line_discount_pct": "0",
                "tax_rate": 5
            }
        ],
        "tenders": []
    }

    if status == "completed":
        payload["tenders"] = [
            {
                "seq": 1,
                "method": "cash",
                "amount": "105.00"
            }
        ]

    return payload


def create_route_transaction(
    client,
    headers,
    status="completed",
    cashier_id="CASHIER001"
):
    txn_id = str(uuid4())

    payload = route_transaction_payload(status)
    payload["cashier_id"] = cashier_id

    response = client.post(
        BASE_URL,
        json=payload,
        headers={
            **headers,
            "Idempotency-Key": txn_id
        }
    )

    return txn_id, response


def discounted_payload():
    payload = route_transaction_payload()

    payload["lines"][0]["line_discount_pct"] = "11"
    payload["tenders"][0]["amount"] = "93.45"

    return payload


# ==================================================
# CREATE TRANSACTION VALIDATION
# ==================================================

def test_create_transaction_invalid_idempotency_key(client):
    _, headers = create_route_user(client)

    response = client.post(
        BASE_URL,
        json=route_transaction_payload(),
        headers={
            **headers,
            "Idempotency-Key": "invalid-id"
        }
    )

    assert response.status_code == 400
    assert "valid UUID" in response.json["error"]


def test_create_transaction_non_object_body(client):
    _, headers = create_route_user(client)

    response = client.post(
        BASE_URL,
        data="invalid-json",
        content_type="application/json",
        headers={
            **headers,
            "Idempotency-Key": str(uuid4())
        }
    )

    assert response.status_code == 400
    assert "JSON object" in response.json["error"]


def test_create_transaction_duplicate_idempotency_key(client):
    _, headers = create_route_user(client)

    txn_id = str(uuid4())
    payload = route_transaction_payload()

    first_response = client.post(
        BASE_URL,
        json=payload,
        headers={
            **headers,
            "Idempotency-Key": txn_id
        }
    )

    assert first_response.status_code == 201

    second_response = client.post(
        BASE_URL,
        json=payload,
        headers={
            **headers,
            "Idempotency-Key": txn_id
        }
    )

    assert second_response.status_code == 200
    assert second_response.json["txn_id"] == txn_id
    assert second_response.json["message"] == "Duplicate transaction"


def test_cashier_transaction_uses_authenticated_cashier_id(client):
    cashier_id = "CASHIER_AUTH_001"

    _, headers = create_route_user(
        client,
        role="cashier",
        cashier_id=cashier_id
    )

    payload = route_transaction_payload()
    payload["cashier_id"] = "SPOOFED_CASHIER"

    txn_id = str(uuid4())

    response = client.post(
        BASE_URL,
        json=payload,
        headers={
            **headers,
            "Idempotency-Key": txn_id
        }
    )

    assert response.status_code == 201
    assert response.json["cashier_id"] == cashier_id


def test_cashier_cannot_access_another_cashiers_duplicate(client):
    _, admin_headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        admin_headers,
        cashier_id="CASHIER_OTHER"
    )

    assert create_response.status_code == 201

    _, cashier_headers = create_route_user(
        client,
        role="cashier",
        cashier_id="CASHIER_OWN"
    )

    response = client.post(
        BASE_URL,
        json=route_transaction_payload(),
        headers={
            **cashier_headers,
            "Idempotency-Key": txn_id
        }
    )

    assert response.status_code == 404
    assert response.json["error"] == "Transaction not found"


# ==================================================
# MANAGER APPROVAL VALIDATION
# ==================================================

def test_create_discounted_transaction_without_approval(client):
    _, headers = create_route_user(client)

    response = client.post(
        BASE_URL,
        json=discounted_payload(),
        headers={
            **headers,
            "Idempotency-Key": str(uuid4())
        }
    )

    assert response.status_code == 403
    assert response.json["error"] == "Manager approval required"


def test_create_discounted_transaction_with_invalid_pin(client):
    _, headers = create_route_user(client)

    payload = discounted_payload()
    payload["manager_approval"] = {
        "manager_pin": "wrong-pin",
        "reason_code": "CUSTOMER_REQUEST"
    }

    response = client.post(
        BASE_URL,
        json=payload,
        headers={
            **headers,
            "Idempotency-Key": str(uuid4())
        }
    )

    assert response.status_code == 403
    assert response.json["error"] == "Invalid manager approval"


def test_create_discounted_transaction_with_valid_approval(client):
    _, headers = create_route_user(client)

    payload = discounted_payload()
    payload["manager_approval"] = {
        "manager_pin": "123456",
        "reason_code": "CUSTOMER_REQUEST"
    }

    response = client.post(
        BASE_URL,
        json=payload,
        headers={
            **headers,
            "Idempotency-Key": str(uuid4())
        }
    )

    assert response.status_code == 201
    assert response.json["status"] == "completed"
    assert response.json["discount_total"] == "11.00"


def test_cashier_cannot_approve_own_discount(client):
    _, headers = create_route_user(
        client,
        role="cashier",
        cashier_id="CASHIER001"
    )

    payload = discounted_payload()
    payload["manager_approval"] = {
        "manager_pin": "123456",
        "reason_code": "CUSTOMER_REQUEST"
    }

    response = client.post(
        BASE_URL,
        json=payload,
        headers={
            **headers,
            "Idempotency-Key": str(uuid4())
        }
    )

    assert response.status_code == 403
    assert "Only an Admin or Manager" in response.json["error"]


def test_create_discounted_transaction_when_pin_not_configured(
    app,
    client
):
    _, headers = create_route_user(client)

    app.config["MANAGER_PIN"] = None

    payload = discounted_payload()
    payload["manager_approval"] = {
        "manager_pin": "123456",
        "reason_code": "CUSTOMER_REQUEST"
    }

    response = client.post(
        BASE_URL,
        json=payload,
        headers={
            **headers,
            "Idempotency-Key": str(uuid4())
        }
    )

    assert response.status_code == 403
    assert response.json["error"] == "Manager PIN is not configured"


# ==================================================
# TRANSACTION OWNERSHIP AND READ VALIDATION
# ==================================================

def test_cashier_cannot_read_another_cashiers_transaction(client):
    _, admin_headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        admin_headers,
        cashier_id="CASHIER_OTHER"
    )

    assert create_response.status_code == 201

    _, cashier_headers = create_route_user(
        client,
        role="cashier",
        cashier_id="CASHIER_OWN"
    )

    response = client.get(
        f"{BASE_URL}/{txn_id}",
        headers=cashier_headers
    )

    assert response.status_code == 404
    assert response.json["error"] == "Transaction not found"


def test_update_transaction_invalid_id(client):
    _, headers = create_route_user(client)

    response = client.patch(
        f"{BASE_URL}/invalid-id",
        json={"status": "open"},
        headers=headers
    )

    assert response.status_code == 400
    assert response.json["error"] == "Invalid transaction ID"


def test_update_transaction_not_found(client):
    _, headers = create_route_user(client)

    response = client.patch(
        f"{BASE_URL}/{uuid4()}",
        json={"status": "open"},
        headers=headers
    )

    assert response.status_code == 404


def test_update_completed_transaction_rejected(client):
    _, headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        headers
    )

    assert create_response.status_code == 201

    response = client.patch(
        f"{BASE_URL}/{txn_id}",
        json={"status": "open"},
        headers=headers
    )

    assert response.status_code == 422
    assert "Only open transactions" in response.json["error"]


# ==================================================
# UPDATE TRANSACTION VALIDATION
# ==================================================

def test_update_open_transaction_empty_body(client):
    _, headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        headers,
        status="open"
    )

    assert create_response.status_code == 201

    response = client.patch(
        f"{BASE_URL}/{txn_id}",
        json={},
        headers=headers
    )

    assert response.status_code == 400
    assert "non-empty JSON object" in response.json["error"]


def test_update_open_transaction_unsupported_field(client):
    _, headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        headers,
        status="open"
    )

    assert create_response.status_code == 201

    response = client.patch(
        f"{BASE_URL}/{txn_id}",
        json={"store_id": "STORE002"},
        headers=headers
    )

    assert response.status_code == 400
    assert response.json["error"] == "Unsupported fields"
    assert "store_id" in response.json["fields"]


def test_update_open_transaction_invalid_status(client):
    _, headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        headers,
        status="open"
    )

    assert create_response.status_code == 201

    response = client.patch(
        f"{BASE_URL}/{txn_id}",
        json={"status": "cancelled"},
        headers=headers
    )

    assert response.status_code == 400
    assert "status must be open or completed" in response.json["error"]


def test_update_open_transaction_completion_with_tender_mismatch(client):
    _, headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        headers,
        status="open"
    )

    assert create_response.status_code == 201

    response = client.patch(
        f"{BASE_URL}/{txn_id}",
        json={
            "status": "completed",
            "tenders": [
                {
                    "seq": 1,
                    "method": "cash",
                    "amount": "50.00"
                }
            ]
        },
        headers=headers
    )

    assert response.status_code == 422
    assert "error" in response.json


def test_update_open_transaction_complete_successfully(client):
    _, headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        headers,
        status="open"
    )

    assert create_response.status_code == 201

    response = client.patch(
        f"{BASE_URL}/{txn_id}",
        json={
            "status": "completed",
            "tenders": [
                {
                    "seq": 1,
                    "method": "cash",
                    "amount": "105.00"
                }
            ]
        },
        headers=headers
    )

    assert response.status_code == 200
    assert response.json["status"] == "completed"
    assert response.json["grand_total"] == "105.00"


# ==================================================
# DELETE TRANSACTION VALIDATION
# ==================================================

def test_delete_transaction_invalid_id(client):
    _, headers = create_route_user(client)

    response = client.delete(
        f"{BASE_URL}/invalid-id",
        headers=headers
    )

    assert response.status_code == 400
    assert response.json["error"] == "Invalid transaction ID"


def test_delete_transaction_not_found(client):
    _, headers = create_route_user(client)

    response = client.delete(
        f"{BASE_URL}/{uuid4()}",
        headers=headers
    )

    assert response.status_code == 404


def test_cashier_cannot_cancel_another_cashiers_transaction(client):
    _, admin_headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        admin_headers,
        status="open",
        cashier_id="CASHIER_OTHER"
    )

    assert create_response.status_code == 201

    _, cashier_headers = create_route_user(
        client,
        role="cashier",
        cashier_id="CASHIER_OWN"
    )

    response = client.delete(
        f"{BASE_URL}/{txn_id}",
        headers=cashier_headers
    )

    assert response.status_code == 404


# ==================================================
# RECEIPT RETURN VALIDATION
# ==================================================

def test_receipt_return_invalid_id(client):
    _, headers = create_route_user(client)

    response = client.post(
        f"{BASE_URL}/invalid-id/returns",
        json={
            "lines": [],
            "refund_tender": {
                "method": "cash"
            }
        },
        headers=headers
    )

    assert response.status_code == 400
    assert response.json["error"] == "Invalid transaction ID"


def test_receipt_return_with_invalid_body(client):
    _, headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        headers
    )

    assert create_response.status_code == 201

    response = client.post(
        f"{BASE_URL}/{txn_id}/returns",
        data="invalid-json",
        content_type="application/json",
        headers=headers
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_receipt_return_cashier_cannot_access_other_transaction(client):
    _, admin_headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        admin_headers,
        cashier_id="CASHIER_OTHER"
    )

    assert create_response.status_code == 201

    _, cashier_headers = create_route_user(
        client,
        role="cashier",
        cashier_id="CASHIER_OWN"
    )

    response = client.post(
        f"{BASE_URL}/{txn_id}/returns",
        json={
            "lines": [
                {
                    "line_no": 1,
                    "qty": 1
                }
            ],
            "refund_tender": {
                "method": "cash"
            }
        },
        headers=cashier_headers
    )

    assert response.status_code == 404


# ==================================================
# VOID TRANSACTION VALIDATION
# ==================================================

def test_void_transaction_invalid_id(client):
    _, headers = create_route_user(client)

    response = client.post(
        VOID_URL.format("invalid-id"),
        json={
            "manager_pin": "123456",
            "reason_code": "CUSTOMER_REQUEST"
        },
        headers=headers
    )

    assert response.status_code == 400
    assert response.json["error"] == "Invalid transaction ID"


def test_void_transaction_not_found(client):
    _, headers = create_route_user(client)

    response = client.post(
        VOID_URL.format(str(uuid4())),
        json={
            "manager_pin": "123456",
            "reason_code": "CUSTOMER_REQUEST"
        },
        headers=headers
    )

    assert response.status_code == 404


def test_void_transaction_wrong_pin(client):
    _, headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        headers
    )

    assert create_response.status_code == 201

    response = client.post(
        VOID_URL.format(txn_id),
        json={
            "manager_pin": "wrong-pin",
            "reason_code": "CUSTOMER_REQUEST"
        },
        headers=headers
    )

    assert response.status_code == 403
    assert response.json["error"] == "Invalid manager approval"


def test_void_transaction_missing_reason_code(client):
    _, headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        headers
    )

    assert create_response.status_code == 201

    response = client.post(
        VOID_URL.format(txn_id),
        json={
            "manager_pin": "123456"
        },
        headers=headers
    )

    assert response.status_code == 403
    assert response.json["error"] == "Invalid manager approval"


def test_void_transaction_when_pin_not_configured(app, client):
    _, headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        headers
    )

    assert create_response.status_code == 201

    app.config["MANAGER_PIN"] = None

    response = client.post(
        VOID_URL.format(txn_id),
        json={
            "manager_pin": "123456",
            "reason_code": "CUSTOMER_REQUEST"
        },
        headers=headers
    )

    assert response.status_code == 403
    assert response.json["error"] == "Manager PIN is not configured"


def test_cashier_cannot_void_transaction(client):
    _, admin_headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        admin_headers
    )

    assert create_response.status_code == 201

    _, cashier_headers = create_route_user(
        client,
        role="cashier",
        cashier_id="CASHIER001"
    )

    response = client.post(
        VOID_URL.format(txn_id),
        json={
            "manager_pin": "123456",
            "reason_code": "CUSTOMER_REQUEST"
        },
        headers=cashier_headers
    )

    assert response.status_code == 403


def test_void_transaction_wrong_business_date(client):
    _, headers = create_route_user(client)

    txn_id, create_response = create_route_transaction(
        client,
        headers
    )

    assert create_response.status_code == 201

    with client.application.app_context():
        transaction = db.session.get(Txn, txn_id)
        transaction.business_date = date.today() - timedelta(days=1)
        db.session.commit()

    response = client.post(
        VOID_URL.format(txn_id),
        json={
            "manager_pin": "123456",
            "reason_code": "CUSTOMER_REQUEST"
        },
        headers=headers
    )

    assert response.status_code == 422
    assert "same business day" in response.json["error"]
