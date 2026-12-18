"""Acceptance tests T-01 to T-04 (BRD section 18), run through the API.

Every test follows one row of the table: the scenario, the input and the pass condition.
"""
import uuid

from pos.database import db
from pos.database.models import ReturnLine, Tender, Txn, TxnLine

SALE_URL = "/api/v1/transactions"
SYNC_URL = "/api/v1/sync"


def sale_body(cash_amount="2124.00"):
    """Line: qty 2, unit_price 1180.00, discount 10 percent, tax_rate 18."""
    return {"cashier_id": "C01",
            "lines": [{"sku_id": "SKU001", "qty": 2, "unit_price": "1180.00",
                       "line_discount_pct": 10, "tax_rate": 18}],
            "tenders": [{"method": "cash", "amount": cash_amount}]}


def test_t01_discount_and_tax_example(client, app):
    """Input: qty 2, unit_price 1180.00, discount 10 percent, tax_rate 18.
    Expected: gross 2360.00; discount 236.00; line_total 2124.00; tax_component 324.00."""
    txn_id = str(uuid.uuid4())
    response = client.post(SALE_URL, json=sale_body(), headers={"Idempotency-Key": txn_id})

    assert response.status_code == 201
    body = response.get_json()
    assert body["grand_total"] == "2124.00"                 # the only line, so also its line_total
    assert body["tax_total"] == "324.00"                    # tax_component

    with app.app_context():                                 # the stored figures
        sale = db.session.get(Txn, txn_id)
        line = db.session.get(TxnLine, (txn_id, 1))
        assert str(sale.subtotal) == "2360.00"              # gross
        assert str(sale.discount_total) == "236.00"
        assert str(line.line_total) == "2124.00"
        assert str(sale.tax_total) == "324.00"


def test_t02_tender_mismatch(client, count):
    """Input: grand_total 2124.00; tenders cash 2000.00.
    Expected: HTTP 422, tender short; no transaction inserted."""
    response = client.post(SALE_URL, json=sale_body(cash_amount="2000.00"),
                           headers={"Idempotency-Key": str(uuid.uuid4())})

    assert response.status_code == 422
    assert response.get_json() == {"error": "tender short"}
    assert (count(Txn), count(TxnLine), count(Tender)) == (0, 0, 0)


def test_t03_duplicate_sync(client, count):
    """Input: the same txn_id posted twice.
    Expected: the second post returns it in duplicates; one row in the txn table."""
    txn_id = str(uuid.uuid4())
    item = dict(sale_body(), txn_id=txn_id, store_id="S001", till_id="T01",
                business_date="2026-12-02", grand_total="2124.00")

    first = client.post(SYNC_URL, json={"transactions": [item]})
    second = client.post(SYNC_URL, json={"transactions": [item]})

    assert first.get_json()["accepted"] == [txn_id]
    assert second.status_code == 200
    assert second.get_json() == {"accepted": [], "duplicates": [txn_id], "rejected": []}
    assert count(Txn) == 1


def test_t04_return_quantity_limit(client, count):
    """Input: sold qty 2; return qty 3.  Expected: HTTP 422."""
    txn_id = str(uuid.uuid4())
    assert client.post(SALE_URL, json=sale_body(), headers={"Idempotency-Key": txn_id}).status_code == 201

    response = client.post(f"{SALE_URL}/{txn_id}/returns",
                           json={"lines": [{"line_no": 1, "qty": 3}], "refund_tender": "cash"})

    assert response.status_code == 422
    assert response.get_json() == {"error": "quantity exceeds sold"}
    assert count(ReturnLine) == 0