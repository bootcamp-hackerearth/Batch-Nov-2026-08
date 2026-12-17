import uuid
import sqlite3
import pytest
from decimal import Decimal
from datetime import date,datetime,timedelta

from pos.api.routes import calculate_transaction
from pos.api import create_app
from pos.central.database import SessionLocal
from pos.central.models import Txn
from pos.central.models import TxnLine
from werkzeug.security import generate_password_hash
import pos.api.no_receipt_returns as no_receipt_returns
from pos.till.offline_queue import OfflineQueue
from pos.central.models import Tender
import pos.api.routes as routes
from werkzeug.security import generate_password_hash


def test_t01_discount_and_tax_example():
    lines = [
        {
            "sku_id": "SKU001",
            "qty": 2,
            "unit_price": 1180,
            "line_discount_pct": 10,
            "tax_rate": 18,
        }
    ]

    result = calculate_transaction(lines)

    assert result["subtotal"] == Decimal("2360.00")
    assert result["discount_total"] == Decimal("236.00")
    assert result["grand_total"] == Decimal("2124.00")
    assert result["tax_total"] == Decimal("324.00")
    assert result["lines"][0]["line_total"] == Decimal("2124.00")


def test_t02_tender_mismatch():
    app = create_app()
    client = app.test_client()

    txn_id = str(uuid.uuid4())

    payload = {
        "cashier_id": "CASHIER001",
        "lines": [
            {
                "sku_id": "RICE001",
                "qty": 1,
                "unit_price": 100,
                "line_discount_pct": 0,
                "tax_rate": 5,
            }
        ],
        "tenders": [
            {
                "method": "cash",
                "amount": 50,
            }
        ],
    }

    response = client.post(
        "/api/v1/transactions",
        json=payload,
        headers={"Idempotency-Key": txn_id},
    )

    assert response.status_code == 422
    assert "Tender short" in response.get_json()["error"]

    # Confirm that the rejected transaction was not saved.
    db = SessionLocal()
    try:
        assert db.get(Txn, txn_id) is None
    finally:
        db.close()



def test_t03_duplicate_sync():
    app = create_app()
    client = app.test_client()

    txn_id = str(uuid.uuid4())

    transaction = {
        "txn_id": txn_id,
        "store_id": "S001",
        "till_id": "T01",
        "business_date": "2026-12-16",
        "cashier_id": "CASHIER001",
        "lines": [
            {
                "sku_id": "RICE001",
                "qty": 1,
                "unit_price": 100,
                "line_discount_pct": 0,
                "tax_rate": 5,
            }
        ],
        "subtotal": "100.00",
        "discount_total": "0.00",
        "tax_total": "4.76",
        "grand_total": "100.00",
        "tenders": [
            {
                "method": "cash",
                "amount": "100.00",
            }
        ],
    }

    # First sync request
    first_response = client.post(
        "/api/v1/sync",
        json={"transactions": [transaction]},
    )

    assert first_response.status_code == 200
    assert first_response.get_json()["accepted"] == [txn_id]

    # Send the same transaction again
    second_response = client.post(
        "/api/v1/sync",
        json={"transactions": [transaction]},
    )

    assert second_response.status_code == 200
    assert second_response.get_json()["duplicates"] == [txn_id]
    assert second_response.get_json()["accepted"] == []
    assert second_response.get_json()["rejected"] == []

    # Verify only one transaction exists
    db = SessionLocal()
    try:
        assert db.get(Txn, txn_id) is not None
    finally:
        db.close()

def test_t04_return_quantity_limit():
    app = create_app()
    client = app.test_client()

    txn_id = str(uuid.uuid4())

    # Create a transaction with 2 items sold.
    db = SessionLocal()
    try:
        txn = Txn(
            txn_id=txn_id,
            store_id="S001",
            till_id="T01",
            cashier_id="CASHIER001",
            business_date=date.today(),
            status="completed",
            subtotal=Decimal("200.00"),
            discount_total=Decimal("0.00"),
            tax_total=Decimal("9.52"),
            grand_total=Decimal("200.00"),
            offline=False,
            synced_at=None,
        )

        db.add(txn)

        db.add(TxnLine(
            txn_id=txn_id,
            line_no=1,
            sku_id="RICE001",
            qty=2,
            unit_price=Decimal("100.00"),
            line_discount_pct=Decimal("0.00"),
            tax_rate=5,
            line_total=Decimal("200.00"),
        ))

        db.commit()
    finally:
        db.close()

    # Try returning 3 items when only 2 were sold.
    response = client.post(
        f"/api/v1/transactions/{txn_id}/returns",
        json={
            "lines": [
                {
                    "line_no": 1,
                    "qty": 3,
                }
            ],
            "refund_tender": {
                "method": "cash",
            },
        },
    )

    assert response.status_code == 422
    assert response.get_json()["error"] == (
        "Return quantity exceeds quantity sold"
    )

def test_t05_no_receipt_return_requires_manager_pin(monkeypatch):
    app = create_app()
    client = app.test_client()

    # Use test-only manager credentials.
    monkeypatch.setattr(
        no_receipt_returns, "MANAGER_ID", "TEST_MANAGER"
    )
    monkeypatch.setattr(
        no_receipt_returns,
        "MANAGER_PIN_HASH",
        generate_password_hash("123456"),
    )

    # Generate a unique mobile number for repeatable test runs.
    mobile = f"{uuid.uuid4().int % 10**10:010d}"

    payload = {
        "mobile": mobile,
        "lines": [
            {
                "sku_id": "RICE001",
                "qty": 1,
                "unit_price": 1500,
            }
        ],
    }

    # Without PIN: must be rejected.
    response_without_pin = client.post(
        "/api/v1/returns/no-receipt",
        json=payload,
    )

    assert response_without_pin.status_code == 403

    # With valid test manager credentials: must be created.
    payload["manager_id"] = "TEST_MANAGER"
    payload["manager_pin"] = "123456"

    response_with_pin = client.post(
        "/api/v1/returns/no-receipt",
        json=payload,
    )

    assert response_with_pin.status_code == 201
    assert response_with_pin.get_json()["refund_amount"] == "1500.00"


def test_t06_offline_limit_blocks_card_but_allows_cash(tmp_path):
    queue = OfflineQueue(tmp_path / "test_t06.db")

    # Simulate an offline queue that has been offline for 4 hours and 1 minute.
    old_time = (
        datetime.now() - timedelta(hours=4, minutes=1)
    ).isoformat()

    with sqlite3.connect(queue.db_path) as conn:
        conn.execute(
            """
            INSERT INTO offline_transactions
            (txn_id, transaction_data, status, created_at)
            VALUES (?, ?, 'pending', ?)
            """,
            ("OLD_TXN", '{"txn_id": "OLD_TXN"}', old_time)
        )

    # Card payment must be rejected.
    card_transaction = {
        "txn_id": "CARD_TXN",
        "status": "completed",
        "tenders": [{"method": "card"}]
    }

    with pytest.raises(ValueError, match="Card and UPI"):
        queue.add_transaction(card_transaction)

    # Cash payment must still be accepted.
    cash_transaction = {
        "txn_id": "CASH_TXN",
        "status": "completed",
        "tenders": [{"method": "cash"}]
    }

    result = queue.add_transaction(cash_transaction)

    assert result == "queued"


def test_t07_reconciliation_detects_difference():
    app = create_app()
    client = app.test_client()
    store_id = "T07_" + uuid.uuid4().hex[:8]
    till_id = "T07_" + uuid.uuid4().hex[:8]

    txn_id = str(uuid.uuid4())
    business_date = date.today()

    # Create a completed sale worth ₹10,000.
    db = SessionLocal()

    try:
        txn = Txn(
            txn_id=txn_id,
            store_id= store_id, #"S001",
            till_id= till_id, #"T01",
            cashier_id="C001",
            business_date=business_date,
            status="completed",
            subtotal=Decimal("10000.00"),
            discount_total=Decimal("0.00"),
            tax_total=Decimal("0.00"),
            grand_total=Decimal("10000.00"),
            offline=False,
        )

        tender = Tender(
            txn_id=txn_id,
            seq=1,
            method="cash",
            amount=Decimal("9950.00"),
            reference=None,
        )

        db.add(txn)
        db.add(tender)
        db.commit()

    finally:
        db.close()

    response = client.get(
        "/api/v1/reconciliation",
        query_string={
            "store_id":store_id, #"S001",
            "till_id": till_id ,#"T01",
            "date": business_date.isoformat(),
        },
    )

    assert response.status_code == 200

    result = response.get_json()

    assert result["difference"] == "50.00"
    assert len(result["exceptions"]) > 0



def test_t08_cannot_void_previous_business_day(monkeypatch):
    app = create_app()
    client = app.test_client()

    # Use test-only manager credentials.
    monkeypatch.setattr(routes, "MANAGER_ID", "TEST_MANAGER")
    monkeypatch.setattr(
        routes,
        "MANAGER_PIN_HASH",
        generate_password_hash("123456")
    )

    txn_id = str(uuid.uuid4())
    yesterday = date.today() - timedelta(days=1)

    db = SessionLocal()

    try:
        txn = Txn(
            txn_id=txn_id,
            store_id="T08_STORE",
            till_id="T08_TILL",
            cashier_id="C001",
            business_date=yesterday,
            status="completed",
            subtotal=Decimal("500.00"),
            discount_total=Decimal("0.00"),
            tax_total=Decimal("0.00"),
            grand_total=Decimal("500.00"),
            offline=False,
        )

        db.add(txn)
        db.commit()

    finally:
        db.close()

    response = client.post(
        f"/api/v1/transactions/{txn_id}/void",
        json={
            "manager_id": "TEST_MANAGER",
            "manager_pin": "123456",
            "reason_code": "CUSTOMER_REQUEST",
        },
    )

    assert response.status_code == 422
    assert response.get_json()["error"] == (
        "Transaction can only be voided on the same business day"
    )
