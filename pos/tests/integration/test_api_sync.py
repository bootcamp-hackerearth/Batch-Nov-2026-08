"""Tests for POST /api/v1/sync."""
import uuid
from datetime import datetime

import pytest

from pos.database import db
from pos.database.models import ApprovalLog, Tender, Txn, TxnLine

URL = "/api/v1/sync"


def till_sale(txn_id=None, **changes):
    """One sale as a till sends it: 2 x 1180.00 with 10% off, paid in cash (2124.00)."""
    item = {"txn_id": txn_id or str(uuid.uuid4()), "store_id": "S001", "till_id": "T01",
            "cashier_id": "C01", "business_date": "2026-12-02", "grand_total": "2124.00",
            "lines": [{"sku_id": "SKU001", "qty": 2, "unit_price": "1180.00",
                       "line_discount_pct": 10, "tax_rate": 18}],
            "tenders": [{"method": "cash", "amount": "2124.00"}]}
    item.update(changes)
    return item


def sync(client, *items):
    return client.post(URL, json={"transactions": list(items)})


def test_a_batch_is_accepted(client, app, count):
    a, b = till_sale(), till_sale()
    response = sync(client, a, b)
    assert response.status_code == 200
    assert response.get_json() == {"accepted": [a["txn_id"], b["txn_id"]],
                                   "duplicates": [], "rejected": []}
    assert (count(Txn), count(TxnLine), count(Tender)) == (2, 2, 2)

    with app.app_context():
        row = db.session.get(Txn, a["txn_id"])
        assert row.offline is True and row.status == "completed"
        assert str(row.business_date) == "2026-12-02"          # the till's date, not today
        assert isinstance(row.synced_at, datetime)             # set when the server accepted it


def test_t03_the_same_batch_twice_creates_nothing_new(client, count):
    a = till_sale()
    assert sync(client, a).get_json()["accepted"] == [a["txn_id"]]
    again = sync(client, a)
    assert again.status_code == 200
    assert again.get_json() == {"accepted": [], "duplicates": [a["txn_id"]], "rejected": []}
    assert count(Txn) == 1


def test_t03_the_same_sale_twice_in_one_batch(client, count):
    a = till_sale()
    body = sync(client, a, a).get_json()
    assert body["accepted"] == [a["txn_id"]] and body["duplicates"] == [a["txn_id"]]
    assert count(Txn) == 1


def test_a_sale_already_made_through_the_sale_endpoint_is_a_duplicate(client, make_sale, count):
    make_sale()
    body = sync(client, till_sale(txn_id="11111111-1111-1111-1111-111111111111")).get_json()
    assert body["duplicates"] == ["11111111-1111-1111-1111-111111111111"]
    assert count(Txn) == 1


def test_a_mixed_batch_is_sorted_into_the_three_lists(client, make_sale, count):
    make_sale()
    new, bad = till_sale(), till_sale(grand_total="1.00")
    body = sync(client, new, till_sale(txn_id="11111111-1111-1111-1111-111111111111"), bad).get_json()
    assert body == {"accepted": [new["txn_id"]],
                    "duplicates": ["11111111-1111-1111-1111-111111111111"],
                    "rejected": [{"txn_id": bad["txn_id"], "reason": "totals do not match"}]}
    assert count(Txn) == 2                                  # the old sale plus the new one


@pytest.mark.parametrize("changes, reason", [
    ({"grand_total": "2000.00"}, "totals do not match"),
    ({"grand_total": None}, "grand_total must be a number"),
    ({"tenders": [{"method": "cash", "amount": "2000.00"}]}, "tender short"),
    ({"lines": [{"sku_id": "SKU001", "qty": 0, "unit_price": "1180.00", "tax_rate": 18}]},
     "qty must be a whole number"),
    ({"tenders": [{"method": "card", "amount": "2124.00", "reference": "4111111111111111"}]},
     "full card number not allowed"),
    ({"business_date": None}, "business_date must look like"),
    ({"store_id": None}, "store_id is required"),
    ({"till_id": None}, "till_id is required"),
    ({"cashier_id": None}, "cashier_id is required"),
    ({"lines": []}, "lines must be a non-empty list"),
])
def test_a_bad_sale_is_rejected_with_its_reason(client, count, changes, reason):
    item = till_sale(**changes)
    response = sync(client, item)
    assert response.status_code == 200                      # the batch itself was fine
    body = response.get_json()
    assert body["accepted"] == [] and body["duplicates"] == []
    assert body["rejected"][0]["txn_id"] == item["txn_id"]
    assert reason in body["rejected"][0]["reason"]
    assert count(Txn) == 0


@pytest.mark.parametrize("bad, shown", [
    ({"txn_id": "not-a-uuid"}, "not-a-uuid"),
    ({"txn_id": None}, None),
    ({"txn_id": 42}, None),
    ("just text", None),
])
def test_a_bad_txn_id_or_item_is_rejected(client, bad, shown):
    item = {**till_sale(), **bad} if isinstance(bad, dict) else bad
    body = sync(client, item).get_json()
    assert body["accepted"] == []
    assert body["rejected"][0]["txn_id"] == shown


def test_one_bad_sale_does_not_stop_the_others(client, count):
    first, bad, last = till_sale(), till_sale(grand_total="1.00"), till_sale()
    body = sync(client, first, bad, last).get_json()
    assert body["accepted"] == [first["txn_id"], last["txn_id"]]
    assert len(body["rejected"]) == 1
    assert count(Txn) == 2


def big_discount(**changes):
    return till_sale(
        grand_total="2076.80",
        lines=[{"sku_id": "SKU001", "qty": 2, "unit_price": "1180.00",
                "line_discount_pct": 12, "tax_rate": 18}],
        tenders=[{"method": "cash", "amount": "2076.80"}], **changes)


def test_a_discount_without_an_approval_is_rejected(client, count):
    body = sync(client, big_discount()).get_json()
    assert body["rejected"][0]["reason"] == "manager approval required"
    assert count(Txn) == 0


def test_the_tills_approval_is_accepted_without_a_pin(client, app):
    item = big_discount(approval={"manager_id": "M01", "reason_code": "price_match"})
    assert sync(client, item).get_json()["accepted"] == [item["txn_id"]]
    with app.app_context():
        log = db.session.query(ApprovalLog).one()
        assert (log.action, log.txn_id, log.manager_id, log.reason_code) == (
            "discount_override", item["txn_id"], "M01", "price_match")


# ---- the envelope: 400 ------------------------------------------------------------

def test_501_transactions_is_400_and_500_is_fine(client, count):
    too_many = [till_sale(txn_id=str(uuid.uuid4())) for _ in range(501)]
    response = client.post(URL, json={"transactions": too_many})
    assert response.status_code == 400
    assert response.get_json() == {"error": "a batch can have at most 500 transactions"}
    assert count(Txn) == 0                                  # nothing at all was saved

    # 500 is allowed (these are all rejected quickly, which keeps the test fast)
    response = client.post(URL, json={"transactions": [{"txn_id": "x"}] * 500})
    assert response.status_code == 200
    assert len(response.get_json()["rejected"]) == 500


@pytest.mark.parametrize("body", [{}, {"transactions": "x"}, {"transactions": {}}, [1, 2], "nope"])
def test_the_body_must_have_a_transactions_list(client, body):
    response = client.post(URL, json=body)
    assert response.status_code == 400


def test_an_empty_batch_is_400(client):
    response = client.post(URL, json={"transactions": []})
    assert response.status_code == 400
    assert response.get_json() == {"error": "transactions must not be empty"}


def test_the_body_must_be_json(client):
    assert client.post(URL, data="nope", content_type="application/json").status_code == 400


def test_a_crash_keeps_what_was_already_saved_and_a_retry_finishes_the_job(client, count, monkeypatch):
    first = till_sale()
    second = big_discount(approval={"manager_id": "M01", "reason_code": "price_match"})

    def boom(**values):
        raise RuntimeError("the database went away")

    monkeypatch.setattr("pos.database.models.ApprovalLog", boom)
    assert sync(client, first, second).status_code == 500
    monkeypatch.undo()
    assert count(Txn) == 1                                  # the first sale was already committed

    retry = sync(client, first, second).get_json()          # the till sends the same batch again
    assert retry["duplicates"] == [first["txn_id"]]
    assert retry["accepted"] == [second["txn_id"]]
    assert count(Txn) == 2