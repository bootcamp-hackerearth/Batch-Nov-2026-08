from datetime import date
from uuid import uuid4

import pytest

from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash

from pos.central.extensions import db
from pos.central.models import Txn
from pos.central.models.user import User


BASE_URL = "/api/v1/transactions"
NO_RECEIPT_URL = "/api/v1/returns/no-receipt"
SYNC_URL = "/api/v1/sync"
RECONCILIATION_URL = "/api/v1/reconciliation"


# ==================================================
# AUTHENTICATION HELPERS
# ==================================================

def create_test_user(
    client,
    role="admin",
    cashier_id=None
):
    """Create an authenticated test user and return JWT headers."""

    user_id = str(uuid4())

    with client.application.app_context():

        user = User(
            user_id=user_id,
            username=f"test_{user_id[:8]}",
            password_hash=generate_password_hash("test123"),
            role=role,
            cashier_id=cashier_id,
            is_active=True
        )

        db.session.add(user)
        db.session.commit()

        token = create_access_token(
            identity=user_id
        )

    return user_id, {
        "Authorization": f"Bearer {token}"
    }


# ==================================================
# TRANSACTION HELPERS
# ==================================================

def transaction_payload(status="completed"):
    data = {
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
        data["tenders"] = [
            {
                "seq": 1,
                "method": "cash",
                "amount": "105.00"
            }
        ]

    return data


def create_transaction(
    client,
    status="completed",
    headers=None,
    cashier_id="CASHIER001"
):
    txn_id = str(uuid4())

    payload = transaction_payload(status)
    payload["cashier_id"] = cashier_id

    request_headers = {
        "Idempotency-Key": txn_id
    }

    if headers:
        request_headers.update(headers)

    response = client.post(
        BASE_URL,
        json=payload,
        headers=request_headers
    )

    return txn_id, response


def receipt_return_payload(qty=1):
    return {
        "lines": [
            {
                "line_no": 1,
                "qty": qty
            }
        ],
        "refund_tender": {
            "method": "cash",
            "reference": None
        }
    }


def no_receipt_payload(
    mobile="9876543210",
    unit_price="500.00",
    qty=1
):
    return {
        "mobile": mobile,
        "store_id": "STORE001",
        "till_id": "TILL001",
        "business_date": date.today().isoformat(),
        "lines": [
            {
                "sku_id": "SKU001",
                "qty": qty,
                "unit_price": unit_price
            }
        ]
    }


# ==================================================
# POST TRANSACTION TESTS
# ==================================================

def test_create_transaction_success(client):

    _, headers = create_test_user(client)

    txn_id, response = create_transaction(
        client,
        headers=headers
    )

    print("\nTransaction response:", response.get_json())

    assert response.status_code == 201


def test_create_transaction_missing_idempotency_key(client):

    _, headers = create_test_user(client)

    response = client.post(
        BASE_URL,
        json=transaction_payload(),
        headers=headers
    )

    assert response.status_code == 400
    assert response.is_json
    assert "error" in response.json


def test_create_transaction_invalid_payload(client):

    _, headers = create_test_user(client)

    payload = transaction_payload()
    del payload["store_id"]

    response = client.post(
        BASE_URL,
        json=payload,
        headers={
            **headers,
            "Idempotency-Key": str(uuid4())
        }
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_create_transaction_tender_mismatch(client):

    _, headers = create_test_user(client)

    payload = transaction_payload()
    payload["tenders"][0]["amount"] = "50.00"

    response = client.post(
        BASE_URL,
        json=payload,
        headers={
            **headers,
            "Idempotency-Key": str(uuid4())
        }
    )

    assert response.status_code == 422
    assert "error" in response.json


# ==================================================
# GET TRANSACTION TESTS
# ==================================================

def test_get_existing_transaction(client):

    _, headers = create_test_user(client)

    txn_id, create_response = create_transaction(
        client,
        headers=headers
    )

    assert create_response.status_code == 201

    response = client.get(
        f"{BASE_URL}/{txn_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.is_json
    assert response.json["txn_id"] == txn_id


def test_get_missing_transaction(client):

    _, headers = create_test_user(client)

    response = client.get(
        f"{BASE_URL}/{uuid4()}",
        headers=headers
    )

    assert response.status_code == 404
    assert "error" in response.json


def test_get_transaction_invalid_id(client):

    _, headers = create_test_user(client)

    response = client.get(
        f"{BASE_URL}/invalid-id",
        headers=headers
    )

    assert response.status_code == 400
    assert "error" in response.json


# ==================================================
# PATCH TRANSACTION TEST
# ==================================================

def test_patch_open_transaction(client):

    _, headers = create_test_user(client)

    txn_id, create_response = create_transaction(
        client,
        status="open",
        headers=headers
    )

    assert create_response.status_code == 201

    updated_lines = [
        {
            "line_no": 1,
            "sku_id": "SKU001",
            "qty": 2,
            "unit_price": "100.00",
            "line_discount_pct": "0",
            "tax_rate": 5
        }
    ]

    response = client.patch(
        f"{BASE_URL}/{txn_id}",
        json={"lines": updated_lines},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json["status"] == "open"
    assert response.json["grand_total"] == "210.00"


# ==================================================
# DELETE TRANSACTION TESTS
# ==================================================

def test_cancel_open_transaction(client):

    _, headers = create_test_user(client)

    txn_id, create_response = create_transaction(
        client,
        status="open",
        headers=headers
    )

    assert create_response.status_code == 201

    response = client.delete(
        f"{BASE_URL}/{txn_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json["status"] == "cancelled"


def test_delete_completed_transaction_rejected(client):

    _, headers = create_test_user(client)

    txn_id, create_response = create_transaction(
        client,
        headers=headers
    )

    assert create_response.status_code == 201

    response = client.delete(
        f"{BASE_URL}/{txn_id}",
        headers=headers
    )

    assert response.status_code == 422
    assert "error" in response.json


# ==================================================
# RECEIPT RETURN TESTS
# ==================================================

def test_receipt_return_success(client):

    _, headers = create_test_user(client)

    txn_id, create_response = create_transaction(
        client,
        headers=headers
    )

    assert create_response.status_code == 201

    response = client.post(
        f"{BASE_URL}/{txn_id}/returns",
        json=receipt_return_payload(),
        headers=headers
    )

    assert response.status_code == 201
    assert response.is_json
    assert "return_id" in response.json
    assert response.json["refund_amount"] == "100.00"

    transaction_response = client.get(
        f"{BASE_URL}/{txn_id}",
        headers=headers
    )

    assert transaction_response.status_code == 200
    assert transaction_response.json["status"] == "returned"


def test_receipt_return_exceeds_quantity(client):

    _, headers = create_test_user(client)

    txn_id, create_response = create_transaction(
        client,
        headers=headers
    )

    assert create_response.status_code == 201

    response = client.post(
        f"{BASE_URL}/{txn_id}/returns",
        json=receipt_return_payload(qty=2),
        headers=headers
    )

    assert response.status_code == 422
    assert "error" in response.json


def test_receipt_return_transaction_not_found(client):

    _, headers = create_test_user(client)

    response = client.post(
        f"{BASE_URL}/{uuid4()}/returns",
        json=receipt_return_payload(),
        headers=headers
    )

    assert response.status_code == 404
    assert "error" in response.json


def test_receipt_return_invalid_transaction_id(client):

    _, headers = create_test_user(client)

    response = client.post(
        f"{BASE_URL}/invalid-id/returns",
        json=receipt_return_payload(),
        headers=headers
    )

    assert response.status_code == 400
    assert "error" in response.json


# ==================================================
# NO-RECEIPT RETURN TESTS
# ==================================================

def test_no_receipt_return_success(client):

    _, headers = create_test_user(client)

    response = client.post(
        NO_RECEIPT_URL,
        json=no_receipt_payload(),
        headers=headers
    )

    assert response.status_code == 201
    assert response.json["refund_amount"] == "500.00"
    assert response.json["mobile"] == "9876543210"
    assert "return_id" in response.json


def test_no_receipt_return_invalid_mobile(client):

    _, headers = create_test_user(client)

    response = client.post(
        NO_RECEIPT_URL,
        json=no_receipt_payload(mobile="12345"),
        headers=headers
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_no_receipt_return_daily_limit_exceeded(client):

    _, headers = create_test_user(client)

    response = client.post(
        NO_RECEIPT_URL,
        json=no_receipt_payload(
            unit_price="2100.00"
        ),
        headers=headers
    )

    assert response.status_code == 403
    assert "limit" in response.json["error"].lower()


def test_no_receipt_return_manager_approval_required(client):

    _, headers = create_test_user(client)

    response = client.post(
        NO_RECEIPT_URL,
        json=no_receipt_payload(
            unit_price="1200.00"
        ),
        headers=headers
    )

    assert response.status_code == 403
    assert "approval" in response.json["error"].lower()


def test_no_receipt_return_with_manager_approval(client):

    manager_id, headers = create_test_user(
        client,
        role="manager"
    )

    payload = no_receipt_payload(
        unit_price="1200.00"
    )

    payload["manager_pin"] = "123456"

    response = client.post(
        NO_RECEIPT_URL,
        json=payload,
        headers=headers
    )

    assert response.status_code == 201
    assert response.json["refund_amount"] == "1200.00"
    assert response.json["mobile"] == "9876543210"

    assert response.json["return_id"]


# ==================================================
# VOID TRANSACTION TESTS
# ==================================================

VOID_URL = f"{BASE_URL}/{{}}/void"


def test_void_transaction_success(client):

    _, headers = create_test_user(client)

    txn_id, create_response = create_transaction(
        client,
        headers=headers
    )

    assert create_response.status_code == 201

    response = client.post(
        VOID_URL.format(txn_id),
        json={
            "manager_id": "MANAGER001",
            "manager_pin": "123456",
            "reason_code": "CUSTOMER_REQUEST"
        },
        headers=headers
    )

    assert response.status_code == 200
    assert response.json["txn_id"] == txn_id
    assert response.json["status"] == "voided"
    assert response.json["reason_code"] == "CUSTOMER_REQUEST"

    get_response = client.get(
        f"{BASE_URL}/{txn_id}",
        headers=headers
    )

    assert get_response.json["status"] == "voided"


def test_void_transaction_without_manager_approval(client):

    _, headers = create_test_user(client)

    txn_id, create_response = create_transaction(
        client,
        headers=headers
    )

    assert create_response.status_code == 201

    response = client.post(
        VOID_URL.format(txn_id),
        json={},
        headers=headers
    )

    assert response.status_code == 403
    assert "error" in response.json


def test_void_partially_returned_transaction(client):

    _, headers = create_test_user(client)

    txn_id, create_response = create_transaction(
        client,
        headers=headers
    )

    assert create_response.status_code == 201

    with client.application.app_context():

        transaction = db.session.get(
            Txn,
            txn_id
        )

        transaction.status = "partially_returned"
        db.session.commit()

    response = client.post(
        VOID_URL.format(txn_id),
        json={
            "manager_id": "MANAGER001",
            "manager_pin": "123456",
            "reason_code": "CUSTOMER_REQUEST"
        },
        headers=headers
    )

    assert response.status_code == 422
    assert "completed transactions" in response.json["error"]


def test_void_transaction_invalid_id(client):

    _, headers = create_test_user(client)

    response = client.post(
        VOID_URL.format("invalid-id"),
        json={
            "manager_id": "MANAGER001",
            "manager_pin": "123456",
            "reason_code": "CUSTOMER_REQUEST"
        },
        headers=headers
    )

    assert response.status_code == 400
    assert "error" in response.json


# ==================================================
# TRANSACTION HISTORY API TESTS
# ==================================================

def test_transaction_history_returns_sales(client):

    _, headers = create_test_user(client)

    txn_id, create_response = create_transaction(
        client,
        headers=headers
    )

    assert create_response.status_code == 201

    response = client.get(
        BASE_URL,
        headers=headers
    )

    assert response.status_code == 200

    data = response.json

    assert "transactions" in data
    assert "pagination" in data

    sales = [
        item for item in data["transactions"]
        if item["type"] == "sale"
    ]

    assert len(sales) == 1
    assert sales[0]["txn_id"] == txn_id
    assert sales[0]["amount"] == "105.00"


def test_transaction_history_combines_sales_and_returns(client):

    _, headers = create_test_user(client)

    txn_id, create_response = create_transaction(
        client,
        headers=headers
    )

    assert create_response.status_code == 201

    return_response = client.post(
        NO_RECEIPT_URL,
        json=no_receipt_payload(
            unit_price="500.00"
        ),
        headers=headers
    )

    assert return_response.status_code == 201

    response = client.get(
        BASE_URL,
        headers=headers
    )

    assert response.status_code == 200

    records = response.json["transactions"]

    sales = [
        item for item in records
        if item["type"] == "sale"
    ]

    returns = [
        item for item in records
        if item["type"] == "no_receipt_return"
    ]

    assert len(sales) == 1
    assert len(returns) == 1

    assert sales[0]["txn_id"] == txn_id

    assert (
        returns[0]["return_id"]
        == return_response.json["return_id"]
    )

    assert returns[0]["amount"] == "500.00"
    assert returns[0]["status"] == "Returned"


def test_transaction_history_return_grouping(client):

    _, headers = create_test_user(client)

    payload = no_receipt_payload(
        unit_price="100.00"
    )

    payload["lines"] = [
        {
            "sku_id": "SKU001",
            "qty": 1,
            "unit_price": "100.00"
        },
        {
            "sku_id": "SKU002",
            "qty": 1,
            "unit_price": "200.00"
        }
    ]

    return_response = client.post(
        NO_RECEIPT_URL,
        json=payload,
        headers=headers
    )

    assert return_response.status_code == 201

    return_id = return_response.json["return_id"]

    response = client.get(
        BASE_URL,
        headers=headers
    )

    assert response.status_code == 200

    returns = [
        item for item in response.json["transactions"]
        if item["type"] == "no_receipt_return"
        and item["return_id"] == return_id
    ]

    # Multiple return lines must be grouped into one record.
    assert len(returns) == 1

    assert returns[0]["amount"] == "300.00"
    assert returns[0]["refund_amount"] == "300.00"
    assert returns[0]["total_quantity"] == 2


def test_transaction_history_pagination(client):

    _, headers = create_test_user(client)

    for _ in range(3):

        _, create_response = create_transaction(
            client,
            headers=headers
        )

        assert create_response.status_code == 201

    response = client.get(
        BASE_URL,
        query_string={
            "page": 1,
            "per_page": 2
        },
        headers=headers
    )

    assert response.status_code == 200

    data = response.json

    assert len(data["transactions"]) == 2
    assert data["pagination"]["page"] == 1
    assert data["pagination"]["per_page"] == 2
    assert data["pagination"]["total"] == 3
    assert data["pagination"]["total_pages"] == 2


def test_transaction_history_second_page(client):

    _, headers = create_test_user(client)

    for _ in range(3):

        _, create_response = create_transaction(
            client,
            headers=headers
        )

        assert create_response.status_code == 201

    response = client.get(
        BASE_URL,
        query_string={
            "page": 2,
            "per_page": 2
        },
        headers=headers
    )

    assert response.status_code == 200

    assert len(response.json["transactions"]) == 1
    assert response.json["pagination"]["page"] == 2


def test_transaction_history_invalid_page(client):

    _, headers = create_test_user(client)

    response = client.get(
        BASE_URL,
        query_string={
            "page": "invalid"
        },
        headers=headers
    )

    assert response.status_code == 400
    assert "valid integers" in response.json["error"]


def test_transaction_history_invalid_per_page(client):

    _, headers = create_test_user(client)

    response = client.get(
        BASE_URL,
        query_string={
            "per_page": "invalid"
        },
        headers=headers
    )

    assert response.status_code == 400
    assert "valid integers" in response.json["error"]


def test_transaction_history_zero_page(client):

    _, headers = create_test_user(client)

    response = client.get(
        BASE_URL,
        query_string={
            "page": 0
        },
        headers=headers
    )

    assert response.status_code == 400
    assert "positive numbers" in response.json["error"]


def test_transaction_history_zero_per_page(client):

    _, headers = create_test_user(client)

    response = client.get(
        BASE_URL,
        query_string={
            "per_page": 0
        },
        headers=headers
    )

    assert response.status_code == 400
    assert "positive numbers" in response.json["error"]


def test_transaction_history_maximum_per_page(client):

    _, headers = create_test_user(client)

    for _ in range(2):

        create_transaction(
            client,
            headers=headers
        )

    response = client.get(
        BASE_URL,
        query_string={
            "page": 1,
            "per_page": 200
        },
        headers=headers
    )

    assert response.status_code == 200

    assert response.json["pagination"]["per_page"] == 100


def test_cashier_sees_only_own_sales(client):

    cashier_id = "CASHIER_TEST_001"

    _, cashier_headers = create_test_user(
        client,
        role="cashier",
        cashier_id=cashier_id
    )

    _, admin_headers = create_test_user(
        client,
        role="admin"
    )

    own_txn_id, own_response = create_transaction(
        client,
        headers=admin_headers,
        cashier_id=cashier_id
    )

    other_txn_id, other_response = create_transaction(
        client,
        headers=admin_headers,
        cashier_id="CASHIER_OTHER"
    )

    assert own_response.status_code == 201
    assert other_response.status_code == 201

    response = client.get(
        BASE_URL,
        headers=cashier_headers
    )

    assert response.status_code == 200

    sales = [
        item for item in response.json["transactions"]
        if item["type"] == "sale"
    ]

    returned_ids = [
        item["txn_id"] for item in sales
    ]

    assert own_txn_id in returned_ids
    assert other_txn_id not in returned_ids


# ==================================================
# NO-RECEIPT RETURN DETAILS TEST
# ==================================================

def test_get_no_receipt_return_details(client):

    _, headers = create_test_user(
        client,
        role="manager"
    )

    return_response = client.post(
        NO_RECEIPT_URL,
        json=no_receipt_payload(),
        headers=headers
    )

    assert return_response.status_code == 201

    return_id = return_response.json["return_id"]

    response = client.get(
        f"{NO_RECEIPT_URL}/{return_id}",
        headers=headers
    )

    assert response.status_code == 200

    assert response.json["return_id"] == return_id
    assert response.json["refund_amount"] == "500.00"
    assert response.json["mobile"] == "9876543210"


def test_get_missing_no_receipt_return(client):

    _, headers = create_test_user(client)

    response = client.get(
        f"{NO_RECEIPT_URL}/{uuid4()}",
        headers=headers
    )

    assert response.status_code == 404
    assert "error" in response.json


# ==================================================
# SYNC API TESTS
# ==================================================

def sync_payload(txn_id=None):

    return {
        "txn_id": txn_id or str(uuid4()),
        "store_id": "STORE001",
        "till_id": "TILL001",
        "cashier_id": "CASHIER001",
        "business_date": date.today().isoformat(),
        "offline": True,
        "status": "completed",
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
        "tenders": [
            {
                "seq": 1,
                "method": "cash",
                "amount": "105.00"
            }
        ]
    }


def test_sync_transaction_success(client):

    _, headers = create_test_user(client)

    payload = sync_payload()

    response = client.post(
        SYNC_URL,
        json={"transactions": [payload]},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json["summary"]["synced"] == 1
    assert response.json["summary"]["duplicates"] == 0
    assert response.json["summary"]["rejected"] == 0

    assert payload["txn_id"] in response.json["synced"]


def test_sync_duplicate_transaction(client):

    _, headers = create_test_user(client)

    payload = sync_payload()

    first_response = client.post(
        SYNC_URL,
        json={"transactions": [payload]},
        headers=headers
    )

    assert first_response.json["summary"]["synced"] == 1

    second_response = client.post(
        SYNC_URL,
        json={"transactions": [payload]},
        headers=headers
    )

    assert second_response.status_code == 200
    assert second_response.json["summary"]["duplicates"] == 1

    assert payload["txn_id"] in second_response.json["duplicates"]


def test_sync_invalid_transaction_id(client):

    _, headers = create_test_user(client)

    payload = sync_payload(txn_id="invalid-id")

    response = client.post(
        SYNC_URL,
        json={"transactions": [payload]},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json["summary"]["rejected"] == 1

    assert (
        response.json["rejected"][0]["reason"]
        == "Invalid transaction ID"
    )


def test_sync_missing_transactions(client):

    _, headers = create_test_user(client)

    response = client.post(
        SYNC_URL,
        json={},
        headers=headers
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_sync_empty_transactions(client):

    _, headers = create_test_user(client)

    response = client.post(
        SYNC_URL,
        json={"transactions": []},
        headers=headers
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_sync_invalid_json_body(client):

    _, headers = create_test_user(client)

    response = client.post(
        SYNC_URL,
        data="invalid-json",
        content_type="application/json",
        headers=headers
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_sync_non_object_transaction(client):

    _, headers = create_test_user(client)

    response = client.post(
        SYNC_URL,
        json={"transactions": ["invalid-item"]},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json["summary"]["rejected"] == 1

    assert (
        response.json["rejected"][0]["reason"]
        == "Each transaction must be a JSON object"
    )


def test_sync_invalid_transaction_payload(client):

    _, headers = create_test_user(client)

    payload = sync_payload()
    payload["lines"] = []

    response = client.post(
        SYNC_URL,
        json={"transactions": [payload]},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json["summary"]["synced"] == 0
    assert response.json["summary"]["rejected"] == 1


def test_sync_batch_size_exceeded(client):

    _, headers = create_test_user(client)

    transactions = [
        sync_payload()
        for _ in range(501)
    ]

    response = client.post(
        SYNC_URL,
        json={"transactions": transactions},
        headers=headers
    )

    assert response.status_code == 400
    assert "Maximum 500" in response.json["error"]


def test_sync_mixed_batch(client):

    _, headers = create_test_user(client)

    valid_payload = sync_payload()
    invalid_payload = sync_payload(txn_id="invalid-id")

    response = client.post(
        SYNC_URL,
        json={
            "transactions": [
                valid_payload,
                invalid_payload
            ]
        },
        headers=headers
    )

    assert response.status_code == 200

    assert response.json["summary"]["synced"] == 1
    assert response.json["summary"]["rejected"] == 1
    assert response.json["summary"]["duplicates"] == 0

    assert valid_payload["txn_id"] in response.json["synced"]


# ==================================================
# RECONCILIATION API TESTS
# ==================================================

def reconciliation_url(
    store_id="STORE001",
    till_id="TILL001",
    business_date=None
):

    business_date = (
        business_date or date.today().isoformat()
    )

    return (
        f"{RECONCILIATION_URL}"
        f"?store_id={store_id}"
        f"&till_id={till_id}"
        f"&date={business_date}"
    )


def test_reconciliation_missing_parameters(client):

    _, headers = create_test_user(client)

    response = client.get(
        RECONCILIATION_URL,
        headers=headers
    )

    assert response.status_code == 400
    assert "error" in response.json


def test_reconciliation_invalid_date(client):

    _, headers = create_test_user(client)

    response = client.get(
        reconciliation_url(
            business_date="18-12-2026"
        ),
        headers=headers
    )

    assert response.status_code == 400
    assert "Invalid date" in response.json["error"]


def test_reconciliation_unknown_store(client):

    _, headers = create_test_user(client)

    response = client.get(
        reconciliation_url(
            store_id="UNKNOWN_STORE",
            till_id="UNKNOWN_TILL"
        ),
        headers=headers
    )

    assert response.status_code == 404
    assert response.json["error"] == "Unknown store or till"


def test_reconciliation_sales_summary(client):

    _, headers = create_test_user(client)

    _, create_response = create_transaction(
        client,
        headers=headers
    )

    assert create_response.status_code == 201

    response = client.get(
        RECONCILIATION_URL,
        query_string={
            "store_id": "STORE001",
            "till_id": "TILL001",
            "date": date.today().isoformat()
        },
        headers=headers
    )

    assert response.status_code == 200

    data = response.json

    assert data["store_id"] == "STORE001"
    assert data["till_id"] == "TILL001"
    assert data["transaction_count"] == 1
    assert data["sales_total"] == "105.00"
    assert data["tender_total"] == "105.00"
    assert data["refund_total"] == "0.00"
    assert data["difference"] == "0.00"
    assert data["balanced"] is True


def test_reconciliation_no_sales_on_date(client):

    _, headers = create_test_user(client)

    _, create_response = create_transaction(
        client,
        headers=headers
    )

    assert create_response.status_code == 201

    response = client.get(
        RECONCILIATION_URL,
        query_string={
            "store_id": "STORE001",
            "till_id": "TILL001",
            "date": "2026-12-17"
        },
        headers=headers
    )

    assert response.status_code == 200

    data = response.json

    assert data["transaction_count"] == 0
    assert data["sales_total"] == "0.00"
    assert data["tender_total"] == "0.00"
    assert data["refund_total"] == "0.00"
    assert data["balanced"] is True


def test_reconciliation_no_receipt_refund(client):

    _, headers = create_test_user(client)

    return_response = client.post(
        NO_RECEIPT_URL,
        json=no_receipt_payload(
            unit_price="500.00"
        ),
        headers=headers
    )

    assert return_response.status_code == 201

    response = client.get(
        RECONCILIATION_URL,
        query_string={
            "store_id": "STORE001",
            "till_id": "TILL001",
            "date": date.today().isoformat()
        },
        headers=headers
    )

    assert response.status_code == 200

    data = response.json

    assert data["no_receipt_refund_total"] == "500.00"
    assert data["receipt_refund_total"] == "0.00"
    assert data["refund_total"] == "500.00"
    assert data["net_sales"] == "-500.00"
    assert data["net_tenders"] == "-500.00"
    assert data["balanced"] is True


def test_reconciliation_no_receipt_only(client):

    _, headers = create_test_user(client)

    return_response = client.post(
        NO_RECEIPT_URL,
        json=no_receipt_payload(
            unit_price="300.00"
        ),
        headers=headers
    )

    assert return_response.status_code == 201

    response = client.get(
        RECONCILIATION_URL,
        query_string={
            "store_id": "STORE001",
            "till_id": "TILL001",
            "date": date.today().isoformat()
        },
        headers=headers
    )

    assert response.status_code == 200
    assert response.json["transaction_count"] == 0
    assert response.json["no_receipt_refund_total"] == "300.00"


def test_reconciliation_different_store(client):

    _, headers = create_test_user(client)

    _, create_response = create_transaction(
        client,
        headers=headers
    )

    assert create_response.status_code == 201

    response = client.get(
        RECONCILIATION_URL,
        query_string={
            "store_id": "STORE002",
            "till_id": "TILL002",
            "date": date.today().isoformat()
        },
        headers=headers
    )

    assert response.status_code == 404
    assert response.json["error"] == "Unknown store or till"
