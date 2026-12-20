"""Acceptance tests T-05 to T-08 (BRD section 18).

T-05, T-07 and T-08 run through the API. T-06 is the till's offline limit, which lives in the
till code (the offline queue), not in the server, so it runs against that code.
"""
import uuid
from datetime import date, datetime, timedelta
from decimal import Decimal

from pos.database import db
from pos.database.models import ApprovalLog, ReturnLine, Tender, Txn
from pos.domain.models import TransactionLine, make_tender
from pos.till.offline_queue import OFFLINE_MESSAGE, OfflineQueue
from pos.till.offline_sale import complete_offline_sale

SALE_URL = "/api/v1/transactions"
MANAGER = {"manager_id": "M01", "manager_pin": "1234", "reason_code": "wrong_entry"}


def sale_body(**changes):
    body = {"cashier_id": "C01",
            "lines": [{"sku_id": "SKU001", "qty": 2, "unit_price": "1180.00",
                       "line_discount_pct": 10, "tax_rate": 18}],
            "tenders": [{"method": "cash", "amount": "2124.00"}]}
    body.update(changes)
    return body


def test_t05_no_receipt_limit(client, app, count):
    """Input: return 1,500 INR without a PIN.
    Expected: HTTP 403; with a valid PIN the return is created."""
    body = {"mobile": "9876543210",
            "lines": [{"sku_id": "SKU009", "qty": 1, "unit_price": "1500.00"}]}

    without_pin = client.post("/api/v1/returns/no-receipt", json=body)
    assert without_pin.status_code == 403
    assert without_pin.get_json() == {"error": "manager approval required"}
    assert count(ReturnLine) == 0

    with_pin = client.post("/api/v1/returns/no-receipt",
                           json=dict(body, manager_id="M01", manager_pin="1234"))
    assert with_pin.status_code == 201
    assert with_pin.get_json()["refund_amount"] == "1500.00"
    assert count(ReturnLine) == 1
    with app.app_context():
        assert db.session.query(ApprovalLog).one().action == "return_no_receipt"


def test_t06_offline_limit():
    """Input: the queue reaches 4 hours and 1 minute.
    Expected: a card tender is refused with the offline limit message; cash is still allowed."""
    queue = OfflineQueue(":memory:")
    start = datetime(2026, 12, 2, 9, 0)
    late = start + timedelta(hours=4, minutes=1)
    line = TransactionLine("a", 1, "SKU001", 2, 118000, 10, 18)

    def sell(txn_id, method, now, reference=None):
        tender = make_tender(txn_id, 1, method, 212400, reference)
        return complete_offline_sale(queue, txn_id, "S001", "T01", "C01", "2026-12-02",
                                     [line], [tender], now=now)

    assert sell("a", "cash", start)["valid"] is True           # the offline clock starts here

    for method in ("card", "upi"):                             # R-05: card and UPI are blocked
        refused = sell(f"x-{method}", method, late, reference="tok_abc")
        assert refused["valid"] is False
        assert refused["error"] == OFFLINE_MESSAGE
    assert len(queue) == 1                                     # refused sales are not queued

    assert sell("c", "cash", late)["valid"] is True            # cash still works
    assert len(queue) == 2


def test_t07_reconciliation_difference(client, count):
    """Input: totals 10,000.00, tenders 9,950.00, no change.
    Expected: difference = 50.00 and an exception row is listed."""
    sale_id = str(uuid.uuid4())
    with client.application.app_context():
        db.session.add(Txn(txn_id=sale_id, store_id="S001", till_id="T01", cashier_id="C01",
                           business_date=date.today(), status="completed",
                           subtotal=Decimal("10000.00"), discount_total=Decimal("0.00"),
                           tax_total=Decimal("0.00"), grand_total=Decimal("10000.00")))
        db.session.flush()
        db.session.add(Tender(txn_id=sale_id, seq=1, method="cash", amount=Decimal("9950.00")))
        db.session.commit()

    response = client.get("/api/v1/reconciliation",
                          query_string={"store_id": "S001", "till_id": "T01",
                                        "date": date.today().isoformat()})
    body = response.get_json()
    assert response.status_code == 200
    assert (body["sales_total"], body["tenders_total"], body["change_given"]) == (
        "10000.00", "9950.00", "0.00")
    assert body["difference"] == "50.00"
    assert body["exceptions"] == [{"txn_id": sale_id, "difference": "50.00"}]


def test_t08_void_rule(client, app):
    """Input: void a sale from the previous business date.  Expected: HTTP 422."""
    txn_id = str(uuid.uuid4())
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    created = client.post(SALE_URL, json=sale_body(business_date=yesterday),
                          headers={"Idempotency-Key": txn_id})
    assert created.status_code == 201

    response = client.post(f"{SALE_URL}/{txn_id}/void", json=MANAGER)

    assert response.status_code == 422
    assert response.get_json() == {"error": "not the same business day"}
    with app.app_context():
        assert db.session.get(Txn, txn_id).status == "completed"      # untouched
        assert db.session.query(ApprovalLog).count() == 0