"""Tests for the two return endpoints (need the MySQL test database: TEST_DATABASE_URL in .env)."""
import uuid
from datetime import date, datetime, timedelta

import pytest
from sqlalchemy.exc import DBAPIError

from pos.api import create_app, settings
from pos.database import db
from pos.database.models import ApprovalLog, ReturnLine, Tender, Txn, TxnLine

TEST_DB = settings.TestingConfig.SQLALCHEMY_DATABASE_URI

pytestmark = pytest.mark.skipif(not TEST_DB, reason="set TEST_DATABASE_URL in .env to run the API tests")

SALE_ID = "11111111-1111-1111-1111-111111111111"
MOBILE = "9876543210"


@pytest.fixture(scope="module")
def app():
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


def count(app, model):
    with app.app_context():
        return db.session.query(model).count()


def make_sale(client, txn_id=SALE_ID, business_date=None, two_lines=False):
    """Sale 1: 2 x 1180.00 with 10% off = 2124.00. Sale 2 adds 1 x 99.00 (total 2223.00)."""
    lines = [{"sku_id": "SKU001", "qty": 2, "unit_price": "1180.00",
              "line_discount_pct": 10, "tax_rate": 18}]
    amount = "2124.00"
    if two_lines:
        lines.append({"sku_id": "SKU002", "qty": 1, "unit_price": "99.00", "tax_rate": 12})
        amount = "2223.00"
    body = {"cashier_id": "C01", "lines": lines, "tenders": [{"method": "cash", "amount": amount}]}
    if business_date:
        body["business_date"] = business_date.isoformat()
    response = client.post("/api/v1/transactions", json=body, headers={"Idempotency-Key": txn_id})
    assert response.status_code == 201
    return txn_id


def return_url(txn_id=SALE_ID):
    return f"/api/v1/transactions/{txn_id}/returns"


def give_back(client, lines, txn_id=SALE_ID, refund_tender="cash"):
    return client.post(return_url(txn_id), json={"lines": lines, "refund_tender": refund_tender})


def sale_status(app, txn_id=SALE_ID):
    with app.app_context():
        return db.session.get(Txn, txn_id).status


# ==== return against a receipt ====================================================

def test_return_one_of_two(client, app):
    make_sale(client)
    response = give_back(client, [{"line_no": 1, "qty": 1}])
    body = response.get_json()
    assert response.status_code == 201
    assert body["refund_amount"] == "1062.00"                 # half of 2124.00
    assert uuid.UUID(body["return_id"])

    with app.app_context():
        row = db.session.query(ReturnLine).one()
        assert (row.return_id, row.original_txn_id, row.line_no, row.qty_returned) == (
            body["return_id"], SALE_ID, 1, 1)
        assert str(row.refund_amount) == "1062.00" and row.mobile is None
    assert sale_status(app) == "partially_returned"


def test_returning_everything_in_steps_ends_as_returned(client, app):
    make_sale(client)
    assert give_back(client, [{"line_no": 1, "qty": 1}]).status_code == 201
    assert sale_status(app) == "partially_returned"
    assert give_back(client, [{"line_no": 1, "qty": 1}]).status_code == 201
    assert sale_status(app) == "returned"

    response = give_back(client, [{"line_no": 1, "qty": 1}])        # nothing left to return
    assert response.status_code == 422
    assert response.get_json() == {"error": "quantity exceeds sold"}


def test_t04_quantity_over_sold(client, app):
    make_sale(client)
    response = give_back(client, [{"line_no": 1, "qty": 3}])
    assert response.status_code == 422
    assert response.get_json() == {"error": "quantity exceeds sold"}
    assert count(app, ReturnLine) == 0
    assert sale_status(app) == "completed"


def test_already_returned_quantity_counts(client):
    make_sale(client)
    give_back(client, [{"line_no": 1, "qty": 1}])
    assert give_back(client, [{"line_no": 1, "qty": 2}]).status_code == 422   # only 1 left


def test_two_lines_in_one_return(client, app):
    make_sale(client, two_lines=True)
    response = give_back(client, [{"line_no": 1, "qty": 2}, {"line_no": 2, "qty": 1}])
    assert response.status_code == 201
    assert response.get_json()["refund_amount"] == "2223.00"
    assert count(app, ReturnLine) == 2
    assert sale_status(app) == "returned"


def test_part_of_a_two_line_sale_is_partial(client, app):
    make_sale(client, two_lines=True)
    give_back(client, [{"line_no": 2, "qty": 1}])
    assert sale_status(app) == "partially_returned"


@pytest.mark.parametrize("days_old, status", [(0, 201), (30, 201), (31, 422)])
def test_r03_thirty_day_window(client, days_old, status):
    make_sale(client, business_date=date.today() - timedelta(days=days_old))
    response = give_back(client, [{"line_no": 1, "qty": 1}])
    assert response.status_code == status
    if status == 422:
        assert response.get_json() == {"error": "older than 30 days"}


def test_unknown_sale_is_404(client):
    response = give_back(client, [{"line_no": 1, "qty": 1}], txn_id=str(uuid.uuid4()))
    assert response.status_code == 404
    assert response.get_json() == {"error": "sale not found"}


def test_a_line_the_sale_does_not_have_is_422(client):
    make_sale(client)
    response = give_back(client, [{"line_no": 9, "qty": 1}])
    assert response.status_code == 422
    assert response.get_json() == {"error": "line not found"}


def test_a_voided_sale_cannot_be_returned(client, app):
    make_sale(client)
    with app.app_context():
        db.session.get(Txn, SALE_ID).status = "voided"
        db.session.commit()
    response = give_back(client, [{"line_no": 1, "qty": 1}])
    assert response.status_code == 422
    assert response.get_json() == {"error": "a voided sale cannot be returned"}


@pytest.mark.parametrize("body, message", [
    ({"refund_tender": "cash"}, "lines must be a non-empty list"),
    ({"lines": [], "refund_tender": "cash"}, "lines must be a non-empty list"),
    ({"lines": [{"line_no": 1, "qty": 1}]}, "refund_tender must be one of"),
    ({"lines": [{"line_no": 1, "qty": 1}], "refund_tender": "cheque"}, "refund_tender must be one of"),
    ({"lines": [{"line_no": 0, "qty": 1}], "refund_tender": "cash"}, "line_no must be a whole number"),
    ({"lines": [{"line_no": 1, "qty": 0}], "refund_tender": "cash"}, "qty must be a whole number"),
    ({"lines": [{"line_no": 1, "qty": 1.5}], "refund_tender": "cash"}, "qty must be a whole number"),
    ({"lines": [{"line_no": 1, "qty": 1}, {"line_no": 1, "qty": 1}], "refund_tender": "cash"},
     "line_no 1 is repeated"),
    ({"lines": ["x"], "refund_tender": "cash"}, "line 1 must be an object"),
])
def test_bad_return_bodies_are_400(client, app, body, message):
    make_sale(client)
    response = client.post(return_url(), json=body)
    assert response.status_code == 400
    assert message in response.get_json()["error"]
    assert count(app, ReturnLine) == 0


def test_return_body_must_be_json(client):
    response = client.post(return_url(), data="nope", content_type="application/json")
    assert response.status_code == 400


def test_txn_id_in_the_url_must_be_a_uuid(client):
    response = client.post("/api/v1/transactions/not-a-uuid/returns",
                           json={"lines": [{"line_no": 1, "qty": 1}], "refund_tender": "cash"})
    assert response.status_code == 400


def test_a_failure_while_saving_a_return_rolls_back(client, app, monkeypatch):
    make_sale(client)

    def boom(**values):
        raise RuntimeError("the database went away")

    monkeypatch.setattr("pos.database.models.ReturnLine", boom)
    response = give_back(client, [{"line_no": 1, "qty": 1}])
    assert response.status_code == 500
    monkeypatch.undo()
    assert count(app, ReturnLine) == 0
    assert sale_status(app) == "completed"


# ==== return without a receipt ====================================================

def no_receipt(client, price, mobile=MOBILE, qty=1, **extra):
    body = {"mobile": mobile, "lines": [{"sku_id": "SKU009", "qty": qty, "unit_price": price}]}
    body.update(extra)
    return client.post("/api/v1/returns/no-receipt", json=body)


MANAGER = {"manager_id": "M01", "manager_pin": "1234"}


def test_t05_1500_without_a_manager_is_403(client, app):
    response = no_receipt(client, "1500.00")
    assert response.status_code == 403
    assert response.get_json() == {"error": "manager approval required"}
    assert count(app, ReturnLine) == 0


def test_t05_1500_with_a_manager_is_created(client, app):
    response = no_receipt(client, "1500.00", **MANAGER)
    body = response.get_json()
    assert response.status_code == 201
    assert body["refund_amount"] == "1500.00"
    with app.app_context():
        row = db.session.query(ReturnLine).one()
        assert (row.return_id, row.original_txn_id, row.mobile, row.line_no) == (
            body["return_id"], None, MOBILE, 1)
        approval = db.session.query(ApprovalLog).one()
        assert (approval.action, approval.txn_id, approval.manager_id) == (
            "return_no_receipt", None, "M01")


@pytest.mark.parametrize("price, status", [("1000.00", 201), ("1000.01", 403)])
def test_r04_manager_is_needed_above_1000(client, price, status):
    assert no_receipt(client, price).status_code == status


def test_r04_daily_limit_adds_up_the_day(client, app):
    assert no_receipt(client, "1500.00", **MANAGER).status_code == 201
    over = no_receipt(client, "600.00")                              # 1500 + 600 = 2100
    assert over.status_code == 403
    assert over.get_json() == {"error": "daily limit reached"}
    assert no_receipt(client, "500.00").status_code == 201           # 1500 + 500 = 2000 exactly
    assert count(app, ReturnLine) == 2
    assert no_receipt(client, "0.01").status_code == 403             # the day is full


def test_r04_limit_is_per_customer(client):
    assert no_receipt(client, "1500.00", **MANAGER).status_code == 201
    assert no_receipt(client, "1500.00", mobile="9123456780", **MANAGER).status_code == 201


def test_r04_yesterdays_returns_do_not_count(client, app):
    with app.app_context():
        db.session.add(ReturnLine(
            return_id=str(uuid.uuid4()), line_no=1, original_txn_id=None, mobile=MOBILE,
            qty_returned=1, refund_amount=1900, created_at=datetime.now() - timedelta(days=1)))
        db.session.commit()
    assert no_receipt(client, "1500.00", **MANAGER).status_code == 201


def test_quantity_multiplies_the_refund(client):
    response = no_receipt(client, "400.00", qty=3, **MANAGER)        # 1200.00 needs a manager
    assert response.status_code == 201
    assert response.get_json()["refund_amount"] == "1200.00"


@pytest.mark.parametrize("body, message", [
    ({"lines": [{"sku_id": "S", "qty": 1, "unit_price": "10.00"}]}, "mobile must be a 10-digit number"),
    ({"mobile": "12345", "lines": [{"sku_id": "S", "qty": 1, "unit_price": "10.00"}]}, "mobile must be"),
    ({"mobile": "98765abcde", "lines": [{"sku_id": "S", "qty": 1, "unit_price": "10.00"}]}, "mobile must be"),
    ({"mobile": MOBILE}, "lines must be a non-empty list"),
    ({"mobile": MOBILE, "lines": []}, "lines must be a non-empty list"),
    ({"mobile": MOBILE, "lines": [{"sku_id": "S", "qty": 0, "unit_price": "10.00"}]}, "qty must be a whole number"),
    ({"mobile": MOBILE, "lines": [{"sku_id": "S", "qty": 1, "unit_price": "abc"}]}, "unit_price must be a number"),
    ({"mobile": MOBILE, "lines": [{"sku_id": "S", "qty": 1, "unit_price": "0.00"}]}, "above zero"),
    ({"mobile": MOBILE, "lines": [{"qty": 1, "unit_price": "10.00"}]}, "sku_id is required"),
    ({"mobile": MOBILE, "lines": [{"sku_id": "S", "qty": 1, "unit_price": "10.00"}], "manager_id": 5},
     "manager_id must be text"),
])
def test_bad_no_receipt_bodies_are_400(client, app, body, message):
    response = client.post("/api/v1/returns/no-receipt", json=body)
    assert response.status_code == 400
    assert message in response.get_json()["error"]
    assert count(app, ReturnLine) == 0


def test_no_receipt_body_must_be_json(client):
    response = client.post("/api/v1/returns/no-receipt", data="nope", content_type="application/json")
    assert response.status_code == 400


def test_a_failure_while_saving_a_no_receipt_return_rolls_back(client, app, monkeypatch):
    def boom(**values):
        raise RuntimeError("the database went away")

    monkeypatch.setattr("pos.database.models.ApprovalLog", boom)
    response = no_receipt(client, "1500.00", **MANAGER)
    assert response.status_code == 500
    monkeypatch.undo()
    assert count(app, ReturnLine) == 0


# ==== the database itself ====================================================

def test_a_return_must_name_its_sale_or_its_customer(app):
    with app.app_context():
        db.session.add(ReturnLine(return_id=str(uuid.uuid4()), line_no=1, original_txn_id=None,
                                  mobile=None, qty_returned=1, refund_amount=100))
        with pytest.raises(DBAPIError):
            db.session.commit()
        db.session.rollback()

def test_a_database_error_while_saving_a_no_receipt_return_undoes_everything(
        client, app, count, monkeypatch):
    """The approval row cannot be saved (its id is taken), so the whole return must be undone."""
    fixed = uuid.uuid4()
    with app.app_context():
        db.session.add(ApprovalLog(id=str(fixed), txn_id=None, action="return_no_receipt",
                                   manager_id="M99"))
        db.session.commit()

    monkeypatch.setattr("uuid.uuid4", lambda: fixed)          # the new approval gets the same id
    response = no_receipt(client, "1500.00", **MANAGER)
    monkeypatch.undo()

    assert response.status_code == 500
    assert count(ReturnLine) == 0                             # the return lines were rolled back
    assert count(ApprovalLog) == 1                            # only the row that was there before