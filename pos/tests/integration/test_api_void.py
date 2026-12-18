"""Tests for POST /api/v1/transactions/{txn_id}/void."""
import uuid
from datetime import date, timedelta

import pytest

from pos.database import db
from pos.database.models import ApprovalLog, ReturnLine, Tender, Txn, TxnLine

SALE_ID = "11111111-1111-1111-1111-111111111111"
MANAGER = {"manager_id": "M01", "manager_pin": "1234", "reason_code": "wrong_entry"}


def void(client, body=None, txn_id=SALE_ID):
    return client.post(f"/api/v1/transactions/{txn_id}/void", json=MANAGER if body is None else body)


def sale_status(app, txn_id=SALE_ID):
    with app.app_context():
        return db.session.get(Txn, txn_id).status


def test_manager_voids_a_sale_from_today(client, app, make_sale, count):
    make_sale()
    response = void(client)
    assert response.status_code == 200
    assert response.get_json() == {"status": "voided"}
    assert sale_status(app) == "voided"

    with app.app_context():
        log = db.session.query(ApprovalLog).one()
        assert (log.action, log.txn_id, log.manager_id, log.reason_code) == (
            "void", SALE_ID, "M01", "wrong_entry")
    # nothing is deleted: a void changes the status and writes a log row
    assert (count(Txn), count(TxnLine), count(Tender)) == (1, 1, 1)


def test_t08_a_sale_from_the_previous_day_cannot_be_voided(client, app, make_sale, count):
    make_sale(business_date=date.today() - timedelta(days=1))
    response = void(client)
    assert response.status_code == 422
    assert response.get_json() == {"error": "not the same business day"}
    assert sale_status(app) == "completed"
    assert count(ApprovalLog) == 0


@pytest.mark.parametrize("body", [
    {},                                                                       # nobody
    {"reason_code": "wrong_entry"},                                           # no manager at all
    {"manager_id": "M01", "reason_code": "wrong_entry"},                      # no PIN
    {"manager_pin": "1234", "reason_code": "wrong_entry"},                    # no manager id
])
def test_only_a_manager_can_void(client, app, make_sale, count, body):
    make_sale()
    response = void(client, body)
    assert response.status_code == 403
    assert response.get_json() == {"error": "manager required"}
    assert sale_status(app) == "completed"
    assert count(ApprovalLog) == 0


def test_a_reason_is_required_once_the_caller_is_a_manager(client, app, make_sale):
    make_sale()
    response = void(client, {"manager_id": "M01", "manager_pin": "1234"})
    assert response.status_code == 400
    assert response.get_json() == {"error": "reason_code is required"}
    assert sale_status(app) == "completed"


def test_a_sale_cannot_be_voided_twice(client, make_sale):
    make_sale()
    assert void(client).status_code == 200
    again = void(client)
    assert again.status_code == 422
    assert again.get_json() == {"error": "only a completed sale can be voided"}


def test_a_sale_with_returns_cannot_be_voided(client, make_sale):
    make_sale()
    client.post(f"/api/v1/transactions/{SALE_ID}/returns",
                json={"lines": [{"line_no": 1, "qty": 1}], "refund_tender": "cash"})
    response = void(client)
    assert response.status_code == 422
    assert response.get_json() == {"error": "only a completed sale can be voided"}


def test_a_voided_sale_cannot_be_returned(client, make_sale, count):
    make_sale()
    void(client)
    response = client.post(f"/api/v1/transactions/{SALE_ID}/returns",
                           json={"lines": [{"line_no": 1, "qty": 1}], "refund_tender": "cash"})
    assert response.status_code == 422
    assert count(ReturnLine) == 0


def test_unknown_sale_is_404(client):
    response = void(client, txn_id=str(uuid.uuid4()))
    assert response.status_code == 404
    assert response.get_json() == {"error": "sale not found"}


def test_txn_id_in_the_url_must_be_a_uuid(client):
    assert void(client, txn_id="not-a-uuid").status_code == 400


@pytest.mark.parametrize("body, message", [
    ({"manager_id": 5, "manager_pin": "1234", "reason_code": "x"}, "manager_id must be text"),
    ({"manager_id": "M01", "manager_pin": "1234", "reason_code": "r" * 31}, "reason_code must be text"),
])
def test_bad_void_bodies_are_400(client, make_sale, body, message):
    make_sale()
    response = void(client, body)
    assert response.status_code == 400
    assert message in response.get_json()["error"]


@pytest.mark.parametrize("raw", ["not json", "[1]"])
def test_void_body_must_be_a_json_object(client, make_sale, raw):
    make_sale()
    response = client.post(f"/api/v1/transactions/{SALE_ID}/void", data=raw,
                           content_type="application/json")
    assert response.status_code == 400


def test_a_failure_while_voiding_rolls_back(client, app, make_sale, count, monkeypatch):
    make_sale()

    def boom(**values):
        raise RuntimeError("the database went away")

    monkeypatch.setattr("pos.database.models.ApprovalLog", boom)
    response = void(client)
    assert response.status_code == 500
    monkeypatch.undo()
    assert sale_status(app) == "completed"          # the status change was rolled back too
    assert count(ApprovalLog) == 0