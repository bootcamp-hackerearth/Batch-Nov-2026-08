
import pytest
from datetime import date, timedelta

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from werkzeug.security import generate_password_hash

from pos.api import transactions
from pos.api.app import app
from pos.database.models import Base, ApprovalRecord, Txn, Tender
from decimal import Decimal


# Create a separate test database for each test
@pytest.fixture
def client(tmp_path, monkeypatch):

    database_path = tmp_path / "test.db"

    engine = create_engine(
        "sqlite:///" + str(database_path).replace("\\", "/"),
        connect_args={"check_same_thread": False}
    )

    Base.metadata.create_all(engine)

    TestSession = sessionmaker(bind=engine)

    monkeypatch.setattr(
        transactions,
        "SessionLocal",
        TestSession
    )

    # Set manager credentials for testing
    monkeypatch.setenv("POS_MANAGER_ID", "M001")
    monkeypatch.setenv(
        "POS_MANAGER_PIN_HASH",
        generate_password_hash("1234")
    )

    yield app.test_client()

    engine.dispose()


# Test 1: Create a transaction
def test_create_transaction(client):

    response = client.post(
        "/api/v1/transactions",
        headers={
            "Idempotency-Key": "423e4567-e89b-12d3-a456-426614174000"
        },
        json={
            "lines": [
                {"sku_id": "P101", "qty": 2, "unit_price": "60.00"}
            ],
            "tenders": [
                {"method": "cash", "amount": "120.00"}
            ]
        }
    )

    assert response.status_code == 201


# Test 2: Prevent duplicate transactions
def test_duplicate_transaction(client):

    headers = {
        "Idempotency-Key": "523e4567-e89b-12d3-a456-426614174000"
    }

    data = {
        "lines": [
            {"sku_id": "P101", "qty": 2, "unit_price": "60.00"}
        ],
        "tenders": [
            {"method": "cash", "amount": "120.00"}
        ]
    }

    first_response = client.post(
        "/api/v1/transactions",
        headers=headers,
        json=data
    )

    second_response = client.post(
        "/api/v1/transactions",
        headers=headers,
        json=data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 200


# Test 3: Reject incorrect payment amount
def test_tender_mismatch(client):

    response = client.post(
        "/api/v1/transactions",
        headers={
            "Idempotency-Key": "623e4567-e89b-12d3-a456-426614174000"
        },
        json={
            "lines": [
                {"sku_id": "P101", "qty": 2, "unit_price": "60.00"}
            ],
            "tenders": [
                {"method": "cash", "amount": "100.00"}
            ]
        }
    )

    assert response.status_code == 422


# Test 4: Reject discount without manager approval
def test_discount_needs_approval(client):

    response = client.post(
        "/api/v1/transactions",
        headers={
            "Idempotency-Key": "723e4567-e89b-12d3-a456-426614174000"
        },
        json={
            "lines": [
                {
                    "sku_id": "P101",
                    "qty": 2,
                    "unit_price": "60.00",
                    "line_discount_pct": 12
                }
            ],
            "tenders": [
                {"method": "cash", "amount": "105.60"}
            ]
        }
    )

    assert response.status_code == 403


# Test 5: Allow discount with valid manager approval
def test_manager_approved_discount(client):

    txn_id = "823e4567-e89b-12d3-a456-426614174000"

    response = client.post(
        "/api/v1/transactions",
        headers={"Idempotency-Key": txn_id},
        json={
            "lines": [
                {
                    "sku_id": "P101",
                    "qty": 2,
                    "unit_price": "60.00",
                    "line_discount_pct": 12
                }
            ],
            "tenders": [
                {"method": "cash", "amount": "105.60"}
            ],
            "manager_id": "M001",
            "manager_pin": "1234",
            "reason_code": "price_match"
        }
    )

    assert response.status_code == 201

    db = transactions.SessionLocal()

    try:
        approval = db.query(ApprovalRecord).filter_by(
            txn_id=txn_id
        ).first()

        assert approval is not None
        assert approval.manager_id == "M001"
        assert approval.reason_code == "price_match"
        assert approval.action == "discount_override"

    finally:
        db.close()


# Test 6: Reject an empty request
def test_invalid_request_body(client):

    response = client.post(
        "/api/v1/transactions",
        json={}
    )

    assert response.status_code == 400


# Test 7: Successfully void a transaction
def test_void_transaction_success(client):

    txn_id = "923e4567-e89b-12d3-a456-426614174000"

    create_response = client.post(
        "/api/v1/transactions",
        headers={"Idempotency-Key": txn_id},
        json={
            "lines": [
                {"sku_id": "P101", "qty": 2, "unit_price": "60.00"}
            ],
            "tenders": [
                {"method": "cash", "amount": "120.00"}
            ]
        }
    )

    assert create_response.status_code == 201

    response = client.post(
        f"/api/v1/transactions/{txn_id}/void",
        json={
            "manager_id": "M001",
            "manager_pin": "1234",
            "reason_code": "other"
        }
    )

    assert response.status_code == 200
    assert response.json["status"] == "voided"

    # Check whether approval was saved
    db = transactions.SessionLocal()

    try:
        approval = db.query(ApprovalRecord).filter_by(
            txn_id=txn_id,
            action="void"
        ).first()

        assert approval is not None
        assert approval.manager_id == "M001"

    finally:
        db.close()


# Test 8: Reject void with incorrect manager PIN
def test_void_transaction_invalid_manager(client):

    txn_id = "a23e4567-e89b-12d3-a456-426614174000"

    client.post(
        "/api/v1/transactions",
        headers={"Idempotency-Key": txn_id},
        json={
            "lines": [
                {"sku_id": "P101", "qty": 2, "unit_price": "60.00"}
            ],
            "tenders": [
                {"method": "cash", "amount": "120.00"}
            ]
        }
    )

    response = client.post(
        f"/api/v1/transactions/{txn_id}/void",
        json={
            "manager_id": "M001",
            "manager_pin": "wrong"
        }
    )

    assert response.status_code == 403


# Test 9: Reject void for a previous business day
def test_void_previous_day_transaction(client):

    txn_id = "b23e4567-e89b-12d3-a456-426614174000"

    # First create a completed transaction
    client.post(
        "/api/v1/transactions",
        headers={"Idempotency-Key": txn_id},
        json={
            "lines": [
                {"sku_id": "P101", "qty": 2, "unit_price": "60.00"}
            ],
            "tenders": [
                {"method": "cash", "amount": "120.00"}
            ]
        }
    )

    # Change its business date to yesterday
    db = transactions.SessionLocal()

    try:
        txn = db.query(transactions.Txn).filter_by(
            txn_id=txn_id
        ).first()

        txn.business_date = date.today() - timedelta(days=1)

        db.commit()

    finally:
        db.close()

    # Try to void the previous-day transaction
    response = client.post(
        f"/api/v1/transactions/{txn_id}/void",
        json={
            "manager_id": "M001",
            "manager_pin": "1234"
        }
    )

    assert response.status_code == 422
    assert "same business day" in response.json["error"]


# Test 10: Sync a valid offline transaction
def test_sync_transaction_success(client):

    response = client.post(
        "/api/v1/sync",
        json={
            "transactions": [
                {
                    "txn_id": "SYNC-T001",
                    "grand_total": 12000,
                    "lines": [
                        {
                            "line_no": 1,
                            "sku_id": "P101",
                            "qty": 2,
                            "unit_price": 6000,
                            "tax_rate": 18
                        }
                    ]
                }
            ]
        }
    )

    assert response.status_code == 200
    assert response.json["accepted"] == 1
    assert response.json["duplicates"] == []
    assert response.json["rejected"] == []


# Test 11: Reject a batch containing more than 500 transactions
def test_sync_batch_limit(client):

    response = client.post(
        "/api/v1/sync",
        json={
            "transactions": [{}] * 501
        }
    )

    assert response.status_code == 400
    assert "500" in response.json["error"]


# Test 12: Reject a transaction with incorrect total
def test_sync_invalid_transaction_total(client):

    response = client.post(
        "/api/v1/sync",
        json={
            "transactions": [
                {
                    "txn_id": "SYNC-T002",
                    "grand_total": 9999,
                    "lines": [
                        {
                            "line_no": 1,
                            "sku_id": "P101",
                            "qty": 2,
                            "unit_price": 6000,
                            "tax_rate": 18
                        }
                    ]
                }
            ]
        }
    )

    assert response.status_code == 200
    assert response.json["accepted"] == 0
    assert len(response.json["rejected"]) == 1

# Test 13: Successful reconciliation
def test_reconciliation_success(client):

    response = client.get(
        "/api/v1/reconciliation",
        query_string={
            "store_id": "S001",
            "till_id": "T01",
            "date": date.today().isoformat()
        }
    )

    assert response.status_code == 200
    assert "difference" in response.json
    assert "exceptions" in response.json


# Test 14: Unknown store
def test_reconciliation_unknown_store(client):

    response = client.get(
        "/api/v1/reconciliation",
        query_string={
            "store_id": "S999",
            "till_id": "T01",
            "date": date.today().isoformat()
        }
    )

    assert response.status_code == 404


# Test 15: Unknown till
def test_reconciliation_unknown_till(client):

    response = client.get(
        "/api/v1/reconciliation",
        query_string={
            "store_id": "S001",
            "till_id": "T99",
            "date": date.today().isoformat()
        }
    )

    assert response.status_code == 404


# Test 16: Invalid date
def test_reconciliation_invalid_date(client):

    response = client.get(
        "/api/v1/reconciliation",
        query_string={
            "store_id": "S001",
            "till_id": "T01",
            "date": "invalid-date"
        }
    )

    assert response.status_code == 400


# Test 17: Reconciliation difference
def test_reconciliation_difference(client):

    db = transactions.SessionLocal()

    try:
        txn_id = "923e4567-e89b-12d3-a456-426614174000"

        db.add(Txn(
            txn_id=txn_id,
            store_id="S001",
            till_id="T01",
            cashier_id="C001",
            business_date=date.today(),
            status="completed",
            subtotal=Decimal("10000.00"),
            discount_total=Decimal("0.00"),
            tax_total=Decimal("0.00"),
            grand_total=Decimal("10000.00"),
            offline=False
        ))

        db.add(Tender(
            txn_id=txn_id,
            seq=1,
            method="cash",
            amount=Decimal("9950.00"),
            reference=None
        ))

        db.commit()

    finally:
        db.close()

    response = client.get(
        "/api/v1/reconciliation",
        query_string={
            "store_id": "S001",
            "till_id": "T01",
            "date": date.today().isoformat()
        }
    )

    assert response.status_code == 200
    assert Decimal(response.json["difference"]) == Decimal("50.00")
    assert len(response.json["exceptions"]) == 1
