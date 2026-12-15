
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from werkzeug.security import generate_password_hash

from pos.api import transactions
from pos.api.app import app
from pos.database.models import Base, ApprovalRecord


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

    # Configure test manager credentials
    monkeypatch.setenv("POS_MANAGER_ID", "M001")
    monkeypatch.setenv(
        "POS_MANAGER_PIN_HASH",
        generate_password_hash("1234")
    )

    yield app.test_client()

    engine.dispose()


def test_create_transaction(client):
    response = client.post(
        "/api/v1/transactions",
        headers={"Idempotency-Key": "423e4567-e89b-12d3-a456-426614174000"},
        json={
            "lines": [{"sku_id": "P101", "qty": 2, "unit_price": "60.00"}],
            "tenders": [{"method": "cash", "amount": "120.00"}]
        }
    )

    assert response.status_code == 201


def test_duplicate_transaction(client):
    headers = {
        "Idempotency-Key": "523e4567-e89b-12d3-a456-426614174000"
    }

    data = {
        "lines": [{"sku_id": "P101", "qty": 2, "unit_price": "60.00"}],
        "tenders": [{"method": "cash", "amount": "120.00"}]
    }

    first_response = client.post(
        "/api/v1/transactions", headers=headers, json=data
    )
    second_response = client.post(
        "/api/v1/transactions", headers=headers, json=data
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 200


def test_tender_mismatch(client):
    response = client.post(
        "/api/v1/transactions",
        headers={"Idempotency-Key": "623e4567-e89b-12d3-a456-426614174000"},
        json={
            "lines": [{"sku_id": "P101", "qty": 2, "unit_price": "60.00"}],
            "tenders": [{"method": "cash", "amount": "100.00"}]
        }
    )

    assert response.status_code == 422


def test_discount_needs_approval(client):
    response = client.post(
        "/api/v1/transactions",
        headers={"Idempotency-Key": "723e4567-e89b-12d3-a456-426614174000"},
        json={
            "lines": [{
                "sku_id": "P101",
                "qty": 2,
                "unit_price": "60.00",
                "line_discount_pct": 12
            }],
            "tenders": [{"method": "cash", "amount": "105.60"}]
        }
    )

    assert response.status_code == 403


def test_manager_approved_discount(client):
    txn_id = "823e4567-e89b-12d3-a456-426614174000"

    response = client.post(
        "/api/v1/transactions",
        headers={"Idempotency-Key": txn_id},
        json={
            "lines": [{
                "sku_id": "P101",
                "qty": 2,
                "unit_price": "60.00",
                "line_discount_pct": 12
            }],
            "tenders": [{"method": "cash", "amount": "105.60"}],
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


def test_invalid_request_body(client):
    response = client.post(
        "/api/v1/transactions",
        json={}
    )

    assert response.status_code == 400
