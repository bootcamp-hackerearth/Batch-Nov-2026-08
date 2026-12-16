"""Tests for POST /api/v1/transactions (needs a MySQL test database: TEST_DATABASE_URL in .env)."""
import pytest

from pos.api import create_app, settings
from pos.database import db, repository
from pos.database.models import ApprovalLog, ReturnLine, Tender, Txn, TxnLine

TEST_DB = settings.TestingConfig.SQLALCHEMY_DATABASE_URI

pytestmark = pytest.mark.skipif(not TEST_DB, reason="set TEST_DATABASE_URL in .env to run the API tests")

URL = "/api/v1/transactions"
TXN_ID = "11111111-1111-1111-1111-111111111111"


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


def line(**changes):
    values = {"sku_id": "SKU001", "qty": 2, "unit_price": "1180.00",
              "line_discount_pct": 10, "tax_rate": 18}
    values.update(changes)
    return values


def sale(**changes):
    body = {"cashier_id": "C01", "business_date": "2026-12-03",
            "lines": [line()], "tenders": [{"method": "cash", "amount": "2124.00"}]}
    body.update(changes)
    return body


def post(client, body, key=TXN_ID):
    headers = {"Idempotency-Key": key} if key else {}
    return client.post(URL, json=body, headers=headers)


# ---- 201 / 200 ----------------------------------------------------------------

def test_t01_sale_is_created(client, app):
    response = post(client, sale())
    assert response.status_code == 201
    assert response.get_json() == {"txn_id": TXN_ID, "grand_total": "2124.00", "tax_total": "324.00"}

    with app.app_context():
        txn = db.session.get(Txn, TXN_ID)
        assert (txn.status, txn.offline, txn.store_id, txn.till_id) == ("completed", False, "S001", "T01")
        assert str(txn.subtotal) == "2360.00" and str(txn.discount_total) == "236.00"
        saved_line = db.session.get(TxnLine, (TXN_ID, 1))
        assert str(saved_line.unit_price) == "1180.00" and str(saved_line.line_total) == "2124.00"
        assert db.session.get(Tender, (TXN_ID, 1)).method == "cash"


def test_same_txn_id_returns_the_stored_sale(client, app):
    first = post(client, sale())
    second = post(client, sale())
    assert (first.status_code, second.status_code) == (201, 200)
    assert second.get_json() == first.get_json()
    assert count(app, Txn) == 1 and count(app, TxnLine) == 1


def test_a_repeat_ignores_the_new_body(client, app):
    post(client, sale())
    repeat = post(client, {"nonsense": True})        # not even a valid sale
    assert repeat.status_code == 200
    assert count(app, Txn) == 1


def test_two_requests_at_once_create_one_sale(client, app, monkeypatch):
    post(client, sale())                              # the other request already won
    real = repository.find_transaction
    calls = []

    def miss_first_time(txn_id):
        calls.append(txn_id)
        return None if len(calls) == 1 else real(txn_id)

    monkeypatch.setattr(repository, "find_transaction", miss_first_time)
    response = post(client, sale())
    assert response.status_code == 200
    assert count(app, Txn) == 1


def test_card_and_split_payments(client, app):
    tenders = [{"method": "cash", "amount": "1000.00"},
               {"method": "upi", "amount": "1124.00", "reference": "gw-ref-001"}]
    assert post(client, sale(tenders=tenders)).status_code == 201
    assert count(app, Tender) == 2

    card = [{"method": "card", "amount": "2124.00", "reference": "tok_abc123"}]
    assert post(client, sale(tenders=card), key="22222222-2222-2222-2222-222222222222").status_code == 201


def test_cash_overpayment_is_a_valid_sale(client):
    cash = [{"method": "cash", "amount": "2500.00"}]
    assert post(client, sale(tenders=cash)).status_code == 201


# ---- 422: tender sum ---------------------------------------------------------

@pytest.mark.parametrize("tenders", [
    [{"method": "cash", "amount": "2000.00"}],                                           # T-02: short
    [{"method": "card", "amount": "2200.00", "reference": "tok"}],                       # card cannot overpay
])
def test_t02_tender_must_match_the_total(client, app, tenders):
    response = post(client, sale(tenders=tenders))
    assert response.status_code == 422
    assert "error" in response.get_json()
    assert count(app, Txn) == 0


def test_t02_error_text(client):
    body = post(client, sale(tenders=[{"method": "cash", "amount": "2000.00"}])).get_json()
    assert body == {"error": "tender short"}


# ---- 403: discount needs approval -------------------------------------------------

def big_discount_sale(**changes):
    return sale(lines=[line(line_discount_pct=12)],
                tenders=[{"method": "cash", "amount": "2076.80"}], **changes)


def test_big_discount_needs_a_manager(client, app):
    response = post(client, big_discount_sale())
    assert response.status_code == 403
    assert response.get_json() == {"error": "manager approval required"}
    assert count(app, Txn) == 0 and count(app, ApprovalLog) == 0


def test_big_discount_with_manager_is_saved_with_its_approval(client, app):
    approval = {"manager_id": "M01", "manager_pin": "1234", "reason_code": "price_match"}
    response = post(client, big_discount_sale(approval=approval))
    assert response.status_code == 201
    with app.app_context():
        row = db.session.query(ApprovalLog).one()
        assert (row.action, row.txn_id, row.manager_id, row.reason_code) == (
            "discount_override", TXN_ID, "M01", "price_match")


def test_the_pin_is_never_stored(app):
    assert "manager_pin" not in [c.name for c in ApprovalLog.__table__.columns]


# ---- 400: bad body --------------------------------------------------------------------

def test_header_is_required(client):
    response = post(client, sale(), key=None)
    assert response.status_code == 400
    assert "Idempotency-Key" in response.get_json()["error"]


def test_header_must_be_a_uuid(client):
    assert post(client, sale(), key="not-a-uuid").status_code == 400


@pytest.mark.parametrize("raw", ["not json", "[1, 2]", "42"])
def test_body_must_be_a_json_object(client, raw):
    response = client.post(URL, data=raw, headers={"Idempotency-Key": TXN_ID,
                                                   "Content-Type": "application/json"})
    assert response.status_code == 400
    assert response.get_json() == {"error": "body must be a JSON object"}


@pytest.mark.parametrize("changes, message", [
    ({"lines": []}, "lines must be a non-empty list"),
    ({"lines": "x"}, "lines must be a non-empty list"),
    ({"tenders": []}, "tenders must be a non-empty list"),
    ({"cashier_id": None}, "cashier_id is required"),
    ({"business_date": "03/12/2026"}, "business_date must look like"),
    ({"offline": "yes"}, "offline must be true or false"),
    ({"approval": "M01"}, "approval must be an object"),
    ({"lines": [line(qty=0)]}, "qty must be a whole number"),
    ({"lines": [line(qty=1.5)]}, "qty must be a whole number"),
    ({"lines": [line(qty="2")]}, "qty must be a whole number"),
    ({"lines": [line(tax_rate=7)]}, "tax_rate must be one of"),
    ({"lines": [line(unit_price="abc")]}, "unit_price must be a number"),
    ({"lines": [line(unit_price="1180.999")]}, "at most 2 decimal places"),
    ({"lines": [line(unit_price=-5)]}, "unit_price cannot be negative"),
    ({"lines": [line(line_discount_pct=120)]}, "line_discount_pct must be from 0 to 100"),
    ({"lines": [line(sku_id="")]}, "sku_id is required"),
    ({"lines": ["not an object"]}, "line 1 must be an object"),
    ({"tenders": [{"method": "cash"}]}, "amount must be a number"),
    ({"tenders": [{"method": "cash", "amount": "0.00"}]}, "positive whole number of paise"),
    ({"tenders": [{"method": "cheque", "amount": "2124.00"}]}, "method not allowed"),
    ({"tenders": [{"method": "card", "amount": "2124.00"}]}, "reference required"),
    ({"tenders": [{"method": "gift_card", "amount": "2124.00", "reference": "1234"}]},
     "gift card balance check required"),
])
def test_bad_bodies_are_400(client, app, changes, message):
    response = post(client, sale(**changes))
    assert response.status_code == 400
    assert message in response.get_json()["error"]
    assert count(app, Txn) == 0


def test_r07_a_full_card_number_is_refused(client, app):
    tenders = [{"method": "card", "amount": "2124.00", "reference": "4111 1111 1111 1111"}]
    response = post(client, sale(tenders=tenders))
    assert response.status_code == 400
    assert response.get_json() == {"error": "full card number not allowed"}
    assert count(app, Txn) == 0


def test_invalid_reason_code_is_400(client):
    approval = {"manager_id": "M01", "manager_pin": "1234", "reason_code": "because"}
    response = post(client, big_discount_sale(approval=approval))
    assert response.status_code == 400
    assert response.get_json() == {"error": "invalid reason code"}


# ---- all or nothing ----------------------------------------------------------------------

def test_a_failure_while_saving_rolls_everything_back(client, app, monkeypatch):
    def boom(**values):
        raise RuntimeError("the database went away")

    monkeypatch.setattr("pos.database.models.ApprovalLog", boom)
    approval = {"manager_id": "M01", "manager_pin": "1234", "reason_code": "price_match"}
    response = post(client, big_discount_sale(approval=approval))

    assert response.status_code == 500
    assert response.get_json() == {"error": "internal server error"}
    assert (count(app, Txn), count(app, TxnLine), count(app, Tender)) == (0, 0, 0)


# ---- JSON for every error ------------------------------------------------------------------

def test_unknown_url_answers_json(client):
    response = client.get("/api/v1/nothing")
    assert response.status_code == 404
    assert "error" in response.get_json()


def test_wrong_method_answers_json(client):
    response = client.get(URL)
    assert response.status_code == 405
    assert "error" in response.get_json()