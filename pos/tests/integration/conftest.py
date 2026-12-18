"""Fixtures for the API tests (they need the MySQL test database: TEST_DATABASE_URL in .env)."""
import pytest

from pos.api import create_app, settings
from pos.database import db
from pos.database.models import ApprovalLog, ReturnLine, Tender, Txn, TxnLine

TEST_DB = settings.TestingConfig.SQLALCHEMY_DATABASE_URI
SALE_ID = "11111111-1111-1111-1111-111111111111"


@pytest.fixture(scope="module")
def app():
    if not TEST_DB:
        pytest.skip("set TEST_DATABASE_URL in .env to run the API tests")
    assert "test" in TEST_DB, "the API tests drop all tables: use a database with 'test' in its name"
    app = create_app("pos.api.settings.TestingConfig")
    with app.app_context():
        db.drop_all()
        db.create_all()
    yield app
    with app.app_context():
        db.drop_all()


@pytest.fixture
def client(app):
    with app.app_context():                 # every test starts with empty tables
        for model in (ReturnLine, ApprovalLog, Tender, TxnLine, Txn):
            db.session.query(model).delete()
        db.session.commit()
    return app.test_client()


@pytest.fixture
def count(app):
    """count(Txn) -> how many rows the table has."""
    def count_rows(model):
        with app.app_context():
            return db.session.query(model).count()
    return count_rows


@pytest.fixture
def make_sale(client):
    """make_sale() creates the sale 2 x 1180.00 with 10% off (2124.00) through the API."""
    def create(txn_id=SALE_ID, business_date=None):
        body = {"cashier_id": "C01",
                "lines": [{"sku_id": "SKU001", "qty": 2, "unit_price": "1180.00",
                           "line_discount_pct": 10, "tax_rate": 18}],
                "tenders": [{"method": "cash", "amount": "2124.00"}]}
        if business_date:
            body["business_date"] = business_date.isoformat()
        response = client.post("/api/v1/transactions", json=body,
                               headers={"Idempotency-Key": txn_id})
        assert response.status_code == 201
        return txn_id
    return create