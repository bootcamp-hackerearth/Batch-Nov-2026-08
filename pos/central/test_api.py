
from datetime import date
from urllib import response
from uuid import uuid4
from pos.central.extensions import db
from pos.central.models import Txn


BASE_URL = "/api/v1/transactions"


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
                "amount": "100.00"
            }
        ]

    return data


def create_transaction(client, status="completed"):
    txn_id = str(uuid4())

    response = client.post(
        BASE_URL,
        json=transaction_payload(status),
        headers={"Idempotency-Key": txn_id}
    )

    return txn_id, response


# --------------------------------------------------
# POST TESTS
# --------------------------------------------------

def test_create_transaction_success(client):
    txn_id, response = create_transaction(client)

    assert response.status_code == 201
    assert response.is_json
    assert response.json["txn_id"] == txn_id
    assert response.json["status"] == "completed"
    assert response.json["grand_total"] == "100.00"


def test_create_transaction_missing_idempotency_key(client):
    response = client.post(
        BASE_URL,
        json=transaction_payload()
    )

    assert response.status_code == 400
    assert response.is_json
    assert "error" in response.json


def test_create_transaction_invalid_payload(client):
    payload = transaction_payload()
    del payload["store_id"]

    response = client.post(
        BASE_URL,
        json=payload,
        headers={"Idempotency-Key": str(uuid4())}
    )

    assert response.status_code == 400
    assert response.is_json
    assert "error" in response.json


def test_create_transaction_tender_mismatch(client):
    payload = transaction_payload()
    payload["tenders"][0]["amount"] = "50.00"

    response = client.post(
        BASE_URL,
        json=payload,
        headers={"Idempotency-Key": str(uuid4())}
    )

    assert response.status_code == 422
    assert response.is_json
    assert "error" in response.json


# --------------------------------------------------
# GET TESTS
# --------------------------------------------------

def test_get_existing_transaction(client):
    txn_id, create_response = create_transaction(client)

    assert create_response.status_code == 201

    response = client.get(f"{BASE_URL}/{txn_id}")

    assert response.status_code == 200
    assert response.is_json
    assert response.json["txn_id"] == txn_id


def test_get_missing_transaction(client):
    missing_id = str(uuid4())

    response = client.get(f"{BASE_URL}/{missing_id}")

    assert response.status_code == 404
    assert response.is_json
    assert "error" in response.json


def test_get_transaction_invalid_id(client):
    response = client.get(f"{BASE_URL}/invalid-id")

    assert response.status_code == 400
    assert response.is_json
    assert "error" in response.json


# --------------------------------------------------
# PATCH TEST
# --------------------------------------------------

def test_patch_open_transaction(client):
    txn_id, create_response = create_transaction(
        client,
        status="open"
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
        json={"lines": updated_lines}
    )

    assert response.status_code == 200
    assert response.is_json
    assert response.json["status"] == "open"
    assert response.json["grand_total"] == "200.00"


# --------------------------------------------------
# DELETE TEST
# --------------------------------------------------

def test_cancel_open_transaction(client):
    txn_id, create_response = create_transaction(
        client,
        status="open"
    )

    assert create_response.status_code == 201

    response = client.delete(f"{BASE_URL}/{txn_id}")

    assert response.status_code == 200
    assert response.is_json
    assert response.json["status"] == "cancelled"


def test_delete_completed_transaction_rejected(client):
    txn_id, create_response = create_transaction(client)

    assert create_response.status_code == 201

    response = client.delete(f"{BASE_URL}/{txn_id}")

    assert response.status_code == 422
    assert response.is_json
    assert "error" in response.json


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


# RECEIPT RETURN TESTS

def test_receipt_return_success(client):
    txn_id, create_response = create_transaction(client)

    assert create_response.status_code == 201

    response = client.post(
        f"{BASE_URL}/{txn_id}/returns",
        json=receipt_return_payload(qty=1)
    )

    assert response.status_code == 201
    assert response.is_json
    assert "return_id" in response.json
    assert response.json["refund_amount"] == "100.00"

    # Verify that the original transaction is fully returned.
    transaction_response = client.get(f"{BASE_URL}/{txn_id}")

    assert transaction_response.status_code == 200
    assert transaction_response.json["status"] == "returned"


def test_receipt_return_exceeds_quantity(client):
    txn_id, create_response = create_transaction(client)

    assert create_response.status_code == 201

    response = client.post(
        f"{BASE_URL}/{txn_id}/returns",
        json=receipt_return_payload(qty=2)
    )

    assert response.status_code == 422
    assert response.is_json
    assert "error" in response.json


def test_receipt_return_transaction_not_found(client):
    missing_txn_id = str(uuid4())

    response = client.post(
        f"{BASE_URL}/{missing_txn_id}/returns",
        json=receipt_return_payload()
    )

    assert response.status_code == 404
    assert response.is_json
    assert "error" in response.json


def test_receipt_return_invalid_transaction_id(client):
    response = client.post(
        f"{BASE_URL}/invalid-id/returns",
        json=receipt_return_payload()
    )

    assert response.status_code == 400
    assert response.is_json
    assert "error" in response.json


NO_RECEIPT_URL = "/api/v1/returns/no-receipt"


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


# NO-RECEIPT RETURN TESTS

def test_no_receipt_return_success(client):
    response = client.post(
        NO_RECEIPT_URL,
        json=no_receipt_payload()
    )

    assert response.status_code == 201
    assert response.is_json
    assert response.json["refund_amount"] == "500.00"
    assert response.json["mobile"] == "9876543210"
    assert "return_id" in response.json


def test_no_receipt_return_invalid_mobile(client):
    response = client.post(
        NO_RECEIPT_URL,
        json=no_receipt_payload(mobile="12345")
    )

    assert response.status_code == 400
    assert response.is_json
    assert "error" in response.json


def test_no_receipt_return_daily_limit_exceeded(client):
    response = client.post(
        NO_RECEIPT_URL,
        json=no_receipt_payload(unit_price="2100.00")
    )

    assert response.status_code == 403
    assert response.is_json
    assert "error" in response.json
    assert "limit" in response.json["error"].lower()


def test_no_receipt_return_manager_approval_required(client):
    response = client.post(
        NO_RECEIPT_URL,
        json=no_receipt_payload(unit_price="1200.00")
    )

    assert response.status_code == 403
    assert response.is_json
    assert "error" in response.json
    assert "approval" in response.json["error"].lower()


def test_no_receipt_return_with_manager_approval(client):
    payload = no_receipt_payload(unit_price="1200.00")
    payload["manager_id"] = "MANAGER001"
    payload["manager_pin"] = "123456"

    response = client.post(
        NO_RECEIPT_URL,
        json=payload
    )

    assert response.status_code == 201
    assert response.is_json
    assert response.json["refund_amount"] == "1200.00"
    assert response.json["mobile"] == "9876543210"

VOID_URL = f"{BASE_URL}/{{}}/void"


def test_void_transaction_success(client):
    txn_id, create_response = create_transaction(client)

    assert create_response.status_code == 201

    response = client.post(
        VOID_URL.format(txn_id),
        json={
            "manager_id": "MANAGER001",
            "manager_pin": "123456",
            "reason_code": "CUSTOMER_REQUEST"
        }
    )

    assert response.status_code == 200
    assert response.json["txn_id"] == txn_id
    assert response.json["status"] == "voided"
    assert response.json["manager_id"] == "MANAGER001"
    assert response.json["reason_code"] == "CUSTOMER_REQUEST"

    # Confirm the updated status is saved in the database.
    get_response = client.get(f"{BASE_URL}/{txn_id}")
    assert get_response.json["status"] == "voided"


def test_void_transaction_without_manager_approval(client):
    txn_id, create_response = create_transaction(client)

    assert create_response.status_code == 201

    response = client.post(
        VOID_URL.format(txn_id),
        json={}
    )

    assert response.status_code == 403
    assert "error" in response.json


def test_void_partially_returned_transaction(client):
    txn_id, create_response = create_transaction(client)

    assert create_response.status_code == 201

    # Set the transaction to partially_returned for this test.
    with client.application.app_context():
        transaction = db.session.get(Txn, txn_id)
        transaction.status = "partially_returned"
        db.session.commit()

    response = client.post(
        VOID_URL.format(txn_id),
        json={
            "manager_id": "MANAGER001",
            "manager_pin": "123456",
            "reason_code": "CUSTOMER_REQUEST"
        }
    )

    assert response.status_code == 422
    assert "completed transactions" in response.json["error"]


def test_void_transaction_invalid_id(client):
    response = client.post(
        VOID_URL.format("invalid-id"),
        json={
            "manager_id": "MANAGER001",
            "manager_pin": "123456",
            "reason_code": "CUSTOMER_REQUEST"
        }
    )

    assert response.status_code == 400
    assert "error" in response.json



# ==================================================
# SYNC API TESTS
# ==================================================

SYNC_URL = "/api/v1/sync"


def sync_payload(txn_id=None):
    """Build a valid offline transaction for sync testing."""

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
                "amount": "100.00"
            }
        ]
    }


# 1. Successful synchronization
def test_sync_transaction_success(client):
    payload = sync_payload()

    response = client.post(
        SYNC_URL,
        json={"transactions": [payload]}
    )

    assert response.status_code == 200
    assert response.is_json
    assert response.json["summary"]["synced"] == 1
    assert response.json["summary"]["duplicates"] == 0
    assert response.json["summary"]["rejected"] == 0
    assert payload["txn_id"] in response.json["synced"]


# 2. Duplicate transaction detection
def test_sync_duplicate_transaction(client):
    payload = sync_payload()

    first_response = client.post(
        SYNC_URL,
        json={"transactions": [payload]}
    )

    assert first_response.json["summary"]["synced"] == 1

    second_response = client.post(
        SYNC_URL,
        json={"transactions": [payload]}
    )

    assert second_response.status_code == 200
    assert second_response.json["summary"]["duplicates"] == 1
    assert payload["txn_id"] in second_response.json["duplicates"]


# 3. Invalid transaction UUID
def test_sync_invalid_transaction_id(client):
    payload = sync_payload(txn_id="invalid-id")

    response = client.post(
        SYNC_URL,
        json={"transactions": [payload]}
    )

    assert response.status_code == 200
    assert response.json["summary"]["rejected"] == 1
    assert response.json["rejected"][0]["reason"] == "Invalid transaction ID"


# 4. Missing transactions field
def test_sync_missing_transactions(client):
    response = client.post(
        SYNC_URL,
        json={}
    )

    assert response.status_code == 400
    assert "error" in response.json


# 5. Empty transaction list
def test_sync_empty_transactions(client):
    response = client.post(
        SYNC_URL,
        json={"transactions": []}
    )

    assert response.status_code == 400
    assert "error" in response.json


# 6. Invalid JSON body
def test_sync_invalid_json_body(client):
    response = client.post(
        SYNC_URL,
        data="invalid-json",
        content_type="application/json"
    )

    assert response.status_code == 400
    assert "error" in response.json


# 7. Non-object transaction item
def test_sync_non_object_transaction(client):
    response = client.post(
        SYNC_URL,
        json={"transactions": ["invalid-item"]}
    )

    assert response.status_code == 200
    assert response.json["summary"]["rejected"] == 1
    assert response.json["rejected"][0]["reason"] == (
        "Each transaction must be a JSON object"
    )


# 8. Invalid transaction payload
def test_sync_invalid_transaction_payload(client):
    payload = sync_payload()
    payload["lines"] = []

    response = client.post(
        SYNC_URL,
        json={"transactions": [payload]}
    )

    assert response.status_code == 200
    assert response.json["summary"]["synced"] == 0
    assert response.json["summary"]["rejected"] == 1


# 9. Batch size limit
def test_sync_batch_size_exceeded(client):
    transactions = [
        sync_payload()
        for _ in range(501)
    ]

    response = client.post(
        SYNC_URL,
        json={"transactions": transactions}
    )

    assert response.status_code == 400
    assert "Maximum 500" in response.json["error"]


# 10. Mixed batch: valid and invalid transactions
def test_sync_mixed_batch(client):
    valid_payload = sync_payload()

    invalid_payload = sync_payload(txn_id="invalid-id")

    response = client.post(
        SYNC_URL,
        json={
            "transactions": [
                valid_payload,
                invalid_payload
            ]
        }
    )

    assert response.status_code == 200
    assert response.json["summary"]["synced"] == 1
    assert response.json["summary"]["rejected"] == 1
    assert response.json["summary"]["duplicates"] == 0

    assert valid_payload["txn_id"] in response.json["synced"]

# ==================================================
# RECONCILIATION API TESTS
# ==================================================

RECONCILIATION_URL = "/api/v1/reconciliation"


def reconciliation_url(
    store_id="STORE001",
    till_id="TILL001",
    business_date=None
):
    business_date = business_date or date.today().isoformat()

    return (
        f"{RECONCILIATION_URL}"
        f"?store_id={store_id}"
        f"&till_id={till_id}"
        f"&date={business_date}"
    )


# 1. Missing required query parameters
def test_reconciliation_missing_parameters(client):
    response = client.get(RECONCILIATION_URL)

    assert response.status_code == 400
    assert response.is_json
    assert "error" in response.json


# 2. Invalid date format
def test_reconciliation_invalid_date(client):
    response = client.get(
        reconciliation_url(business_date="18-12-2026")
    )

    assert response.status_code == 400
    assert "Invalid date" in response.json["error"]


# 3. Unknown store or till
def test_reconciliation_unknown_store(client):
    response = client.get(
        reconciliation_url(
            store_id="UNKNOWN_STORE",
            till_id="UNKNOWN_TILL"
        )
    )

    assert response.status_code == 404
    assert response.json["error"] == "Unknown store or till"


# 4. Successful reconciliation for a completed transaction
def test_reconciliation_sales_summary(client):
    txn_id, create_response = create_transaction(client)

    assert create_response.status_code == 201

    response = client.get(RECONCILIATION_URL, query_string={
        "store_id": "STORE001",
        "till_id": "TILL001",
        "date": date.today().isoformat()
    })

    assert response.status_code == 200
    assert response.is_json

    data = response.json

    assert data["store_id"] == "STORE001"
    assert data["till_id"] == "TILL001"
    assert data["transaction_count"] == 1
    assert data["sales_total"] == "100.00"
    assert data["tender_total"] == "100.00"
    assert data["refund_total"] == "0.00"
    assert data["difference"] == "0.00"
    assert data["balanced"] is True


# 5. Reconciliation for a date with no sales
def test_reconciliation_no_sales_on_date(client):
    txn_id, create_response = create_transaction(client)

    assert create_response.status_code == 201

    response = client.get(
        RECONCILIATION_URL,
        query_string={
            "store_id": "STORE001",
            "till_id": "TILL001",
            "date": "2026-12-17"
        }
    )

    assert response.status_code == 200

    data = response.json

    assert data["transaction_count"] == 0
    assert data["sales_total"] == "0.00"
    assert data["tender_total"] == "0.00"
    assert data["refund_total"] == "0.00"
    assert data["balanced"] is True


# 6. Reconciliation with a no-receipt refund
def test_reconciliation_no_receipt_refund(client):
    return_response = client.post(
        NO_RECEIPT_URL,
        json=no_receipt_payload(unit_price="500.00")
    )

    assert return_response.status_code == 201

    response = client.get(
        RECONCILIATION_URL,
        query_string={
            "store_id": "STORE001",
            "till_id": "TILL001",
            "date": date.today().isoformat()
        }
    )

    assert response.status_code == 200

    data = response.json

    assert data["no_receipt_refund_total"] == "500.00"
    assert data["receipt_refund_total"] == "0.00"
    assert data["refund_total"] == "500.00"
    assert data["net_sales"] == "-500.00"
    assert data["net_tenders"] == "-500.00"
    assert data["balanced"] is True


# 7. Reconciliation for a store with only no-receipt returns
def test_reconciliation_no_receipt_only(client):
    return_response = client.post(
        NO_RECEIPT_URL,
        json=no_receipt_payload(unit_price="300.00")
    )

    assert return_response.status_code == 201

    response = client.get(
        RECONCILIATION_URL,
        query_string={
            "store_id": "STORE001",
            "till_id": "TILL001",
            "date": date.today().isoformat()
        }
    )

    assert response.status_code == 200
    assert response.json["transaction_count"] == 0
    assert response.json["no_receipt_refund_total"] == "300.00"


# 8. Reconciliation for another store
def test_reconciliation_different_store(client):
    txn_id, create_response = create_transaction(client)

    assert create_response.status_code == 201

    response = client.get(
        RECONCILIATION_URL,
        query_string={
            "store_id": "STORE002",
            "till_id": "TILL002",
            "date": date.today().isoformat()
        }
    )

    assert response.status_code == 404
    assert response.json["error"] == "Unknown store or till"
