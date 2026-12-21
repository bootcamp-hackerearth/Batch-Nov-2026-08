"""Tests for GET /api/v1/reconciliation?store_id=&till_id=&date=."""
import uuid
from datetime import date, timedelta
from decimal import Decimal

import pytest

from pos.database import db, reports
from pos.database.models import Tender, Txn

URL = "/api/v1/reconciliation"
TODAY = date.today().isoformat()
YESTERDAY = (date.today() - timedelta(days=1)).isoformat()


def sale_body(**changes):
    """2 x 1180.00 with 10% off = 2124.00, paid in cash."""
    body = {"cashier_id": "C01",
            "lines": [{"sku_id": "SKU001", "qty": 2, "unit_price": "1180.00",
                       "line_discount_pct": 10, "tax_rate": 18}],
            "tenders": [{"method": "cash", "amount": "2124.00"}]}
    body.update(changes)
    return body


def post_sale(client, txn_id=None, **changes):
    txn_id = txn_id or str(uuid.uuid4())
    response = client.post("/api/v1/transactions", json=sale_body(**changes),
                           headers={"Idempotency-Key": txn_id})
    assert response.status_code == 201
    return txn_id


def report(client, store="S001", till="T01", day=TODAY):
    return client.get(URL, query_string={"store_id": store, "till_id": till, "date": day})


def figures(response):
    body = response.get_json()
    return {key: body[key] for key in ("sales_count", "sales_total", "refunds_total",
                                       "tenders_total", "change_given", "difference")}


ZERO = {"sales_count": 0, "sales_total": "0.00", "refunds_total": "0.00",
        "tenders_total": "0.00", "change_given": "0.00", "difference": "0.00"}


def test_a_normal_day_balances(client):
    post_sale(client)
    post_sale(client)
    response = report(client)
    assert response.status_code == 200
    assert figures(response) == {"sales_count": 2, "sales_total": "4248.00",
                                 "refunds_total": "0.00", "tenders_total": "4248.00",
                                 "change_given": "0.00", "difference": "0.00"}
    assert response.get_json()["exceptions"] == []
    assert response.get_json()["store_id"] == "S001" and response.get_json()["date"] == TODAY


def test_cash_change_is_not_a_difference(client):
    post_sale(client, tenders=[{"method": "cash", "amount": "2500.00"}])
    assert figures(report(client)) == {"sales_count": 1, "sales_total": "2124.00",
                                       "refunds_total": "0.00", "tenders_total": "2500.00",
                                       "change_given": "376.00", "difference": "0.00"}


def test_a_return_balances_too(client):
    sale = post_sale(client)
    client.post(f"/api/v1/transactions/{sale}/returns",
                json={"lines": [{"line_no": 1, "qty": 1}], "refund_tender": "cash"})
    body = report(client).get_json()
    assert body["refunds_total"] == "1062.00"
    assert body["sales_total"] == "2124.00"
    assert body["tenders_total"] == "1062.00"           # 2124.00 taken minus 1062.00 paid back
    assert body["difference"] == "0.00" and body["exceptions"] == []


def test_the_totals_are_not_inflated_by_several_tenders_and_return_lines(client):
    """Joining raw tender and return rows would repeat the sale total for each of them."""
    lines = [{"sku_id": "SKU001", "qty": 2, "unit_price": "1180.00", "line_discount_pct": 10, "tax_rate": 18},
             {"sku_id": "SKU002", "qty": 1, "unit_price": "99.00", "tax_rate": 12}]
    tenders = [{"method": "cash", "amount": "1000.00"},
               {"method": "upi", "amount": "1223.00", "reference": "gw-ref-1"}]
    sale = post_sale(client, lines=lines, tenders=tenders)
    client.post(f"/api/v1/transactions/{sale}/returns",
                json={"lines": [{"line_no": 1, "qty": 2}, {"line_no": 2, "qty": 1}],
                      "refund_tender": "cash"})
    assert figures(report(client)) == {"sales_count": 1, "sales_total": "2223.00",
                                       "refunds_total": "2223.00", "tenders_total": "0.00",
                                       "change_given": "0.00", "difference": "0.00"}


def test_a_voided_sale_does_not_count(client):
    keep = post_sale(client)
    gone = post_sale(client)
    client.post(f"/api/v1/transactions/{gone}/void",
                json={"manager_id": "M01", "manager_pin": "1234", "reason_code": "wrong_entry"})
    body = report(client).get_json()
    assert (body["sales_count"], body["sales_total"], body["tenders_total"]) == (1, "2124.00", "2124.00")
    assert keep


def test_only_the_asked_date_counts(client):
    post_sale(client)
    post_sale(client, business_date=YESTERDAY)
    assert figures(report(client))["sales_count"] == 1
    assert figures(report(client, day=YESTERDAY))["sales_count"] == 1


def test_each_till_and_store_is_reported_on_its_own(client):
    post_sale(client)                                     # S001 / T01
    post_sale(client, till_id="T02")
    post_sale(client, till_id="T02")
    post_sale(client, store_id="S002")
    assert figures(report(client, "S001", "T01"))["sales_count"] == 1
    assert figures(report(client, "S001", "T02"))["sales_count"] == 2
    assert figures(report(client, "S002", "T01"))["sales_count"] == 1


def test_a_synced_sale_counts(client):
    item = {"txn_id": str(uuid.uuid4()), "store_id": "S001", "till_id": "T01", "cashier_id": "C01",
            "business_date": TODAY, "grand_total": "2124.00",
            "lines": sale_body()["lines"], "tenders": sale_body()["tenders"]}
    client.post("/api/v1/sync", json={"transactions": [item]})
    assert figures(report(client))["sales_count"] == 1


def test_a_known_till_with_no_sales_that_day_reports_zeros(client):
    post_sale(client, business_date=YESTERDAY)
    response = report(client)
    assert response.status_code == 200
    assert figures(response) == ZERO
    assert response.get_json()["exceptions"] == []


def test_t07_a_sale_that_is_not_fully_paid_is_an_exception(client, app):
    """Sales 10,000.00, tenders 9,950.00, no change: difference 50.00 and an exception row."""
    with app.app_context():
        db.session.add(Txn(txn_id="7" * 8 + "-7777-7777-7777-" + "7" * 12, store_id="S001", till_id="T01",
                           cashier_id="C01", business_date=date.today(), status="completed",
                           subtotal=Decimal("10000.00"), discount_total=Decimal("0.00"),
                           tax_total=Decimal("0.00"), grand_total=Decimal("10000.00")))
        db.session.flush()
        db.session.add(Tender(txn_id="7" * 8 + "-7777-7777-7777-" + "7" * 12, seq=1,
                              method="cash", amount=Decimal("9950.00")))
        db.session.commit()

    response = report(client)
    body = response.get_json()
    assert response.status_code == 200
    assert (body["sales_total"], body["tenders_total"], body["change_given"]) == (
        "10000.00", "9950.00", "0.00")
    assert body["difference"] == "50.00"
    assert body["exceptions"] == [{"txn_id": "77777777-7777-7777-7777-777777777777",
                                   "difference": "50.00"}]


def test_a_good_sale_next_to_a_short_one_is_not_listed(client, app):
    post_sale(client)
    with app.app_context():
        db.session.add(Txn(txn_id="88888888-8888-8888-8888-888888888888", store_id="S001", till_id="T01",
                           cashier_id="C01", business_date=date.today(), status="completed",
                           subtotal=Decimal("100.00"), discount_total=Decimal("0.00"),
                           tax_total=Decimal("0.00"), grand_total=Decimal("100.00")))   # no tender at all
        db.session.commit()
    body = report(client).get_json()
    assert body["difference"] == "100.00"
    assert [e["txn_id"] for e in body["exceptions"]] == ["88888888-8888-8888-8888-888888888888"]


# ---- 404 ----------------------------------------------------------------------

def test_unknown_store_is_404(client):
    post_sale(client)
    response = report(client, store="S999")
    assert response.status_code == 404
    assert response.get_json() == {"error": "unknown store"}


def test_unknown_till_is_404(client):
    post_sale(client)
    response = report(client, till="T99")
    assert response.status_code == 404
    assert response.get_json() == {"error": "unknown till"}


def test_nothing_is_known_before_the_first_sale(client):
    assert report(client).status_code == 404


# ---- 400 ----------------------------------------------------------------------

@pytest.mark.parametrize("query, message", [
    ({"till_id": "T01", "date": TODAY}, "store_id is required"),
    ({"store_id": "S001", "date": TODAY}, "till_id is required"),
    ({"store_id": "S001", "till_id": "T01"}, "date is required"),
    ({"store_id": "S001", "till_id": "T01", "date": "03/12/2026"}, "must look like 2026-12-03"),
    ({"store_id": "S001", "till_id": "T01", "date": "2026-13-45"}, "must look like 2026-12-03"),
    ({"store_id": "S" * 21, "till_id": "T01", "date": TODAY}, "store_id must be at most 20"),
    ({}, "store_id is required"),
])
def test_bad_query_strings_are_400(client, query, message):
    post_sale(client)
    response = client.get(URL, query_string=query)
    assert response.status_code == 400
    assert message in response.get_json()["error"]


def test_the_report_only_answers_get(client):
    assert client.post(URL).status_code == 405


def test_underpaid_sales_correlated_subquery(client, app, make_sale):
    make_sale(business_date=date(2026, 12, 2))
    with app.app_context():
        assert reports.underpaid_sales("S001", "T01", date(2026, 12, 2)) == []