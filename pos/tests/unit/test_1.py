# pos/tests/unit/test_sprint1.py
from datetime import date, datetime, timedelta, timezone
import pytest

from pos.domain.discounts import allow_discount
from pos.domain.models import Tender, Txn, Txn_line
from pos.domain.returns import process_return_with_receipt, process_return_without_receipt
from pos.domain.tenders import prepare_tender, validate_tender
from pos.domain.totals import calculate_transaction_totals
from pos.reports.reconciliation import reconcile_till
from pos.sync.dedup import deduplicate_sync_batch
from pos.till.offline_queue import OfflineQueue
from pos.till.sale_service import SalesStore
from pos.till.void_services import void_transaction


# T-01: 2 items @ 1180.00 INR with 10% discount and 18% GST
def test_t01_totals():
    item = Txn_line("t1", 1, "SKU-001", qty=2, unit_price=118000, line_discount_pct=10, tax_rate=18, line_total=0)

    result = calculate_transaction_totals([item])

    assert result["subtotal"] == 236000       # 2360.00 INR
    assert result["discount_total"] == 23600  # 236.00 INR
    assert result["grand_total"] == 212400    # 2124.00 INR
    assert result["tax_total"] == 32400       # 324.00 INR


# T-02: Bill is 2124.00 INR, customer pays only 2000.00 INR -> rejected
def test_t02_tender_short():
    payment = [Tender("t2", 1, "cash", 200000)]

    with pytest.raises(ValueError, match="tender short"):
        validate_tender(212400, payment)


# T-03: Same txn_id synced twice -> accepted once, second goes to duplicates
def test_t03_duplicate_sync():
    synced_ids = set()
    saved = []
    batch = [{"txn_id": "tx-1"}, {"txn_id": "tx-1"}]

    result = deduplicate_sync_batch(batch, synced_ids, lambda p: saved.append(p["txn_id"]))

    assert result["accepted"] == ["tx-1"]
    assert result["duplicates"] == ["tx-1"]
    assert len(saved) == 1


# T-04: Bought 2 items, tries to return 3 -> rejected
def test_t04_return_qty_limit():
    sale = Txn("t4", "S001", "T01", "C01", date(2026, 11, 1), status="completed")
    item = Txn_line("t4", 1, "SKU-001", qty=2, unit_price=118000, line_discount_pct=10, tax_rate=18, line_total=212400)

    with pytest.raises(ValueError, match="remaining returnable quantity"):
        process_return_with_receipt(sale, [item], {}, [{"line_no": 1, "qty": 3}], date(2026, 11, 10))


# T-05: No-receipt return of 1500.00 INR needs manager PIN
def test_t05_no_receipt_pin():
    pins = {"M01": "1234"}

    with pytest.raises(PermissionError):
        process_return_without_receipt("9876543210", 150000, 0, "M01", None, pins)

    result = process_return_without_receipt("9876543210", 150000, 0, "M01", "1234", pins)
    assert result["refund_amount"] == 150000


# T-06: After 4 hours offline, card is blocked but cash still works
def test_t06_offline_limit(tmp_path):
    queue = OfflineQueue(str(tmp_path / "q.json"), max_tranx=5000, max_hours=4)
    start_time = datetime(2026, 12, 1, 8, 0, tzinfo=timezone.utc)
    after_4h = start_time + timedelta(hours=4, minutes=1)

    queue.append_and_put_back("tx-1", {"txn_id": "tx-1"}, ["cash"], now=start_time)

    with pytest.raises(PermissionError, match="offline limit reached"):
        queue.append_and_put_back("tx-2", {"txn_id": "tx-2"}, ["card"], now=after_4h)

    queue.append_and_put_back("tx-3", {"txn_id": "tx-3"}, ["cash"], now=after_4h)


# T-07: Sales 10,000 vs Tenders 9,950 -> 50.00 INR difference + exception row
def test_t07_reconciliation_mismatch():
    result = reconcile_till("S001", "T01", date(2026, 12, 1), [1000000], [], [995000], [])

    assert result["difference"] == 5000
    assert result["difference_inr"] == "50.00"
    assert len(result["exceptions"]) == 1


# T-08: Voiding a sale from yesterday is rejected
def test_t08_void_previous_day():
    old_sale = Txn("t8", "S001", "T01", "C01", date(2026, 11, 30), status="completed")

    with pytest.raises(ValueError, match="another day"):
        void_transaction(old_sale, date(2026, 12, 1), "M01", "1234", "other", {"M01": "1234"})


# F-01 + F-02 + F-05: Create a sale with card token & test manager discount approval
def test_sale_discount_and_card_token():
    store = SalesStore()
    item = Txn_line("s1", 1, "SKU-001", qty=1, unit_price=118000, line_discount_pct=0, tax_rate=18, line_total=0)
    card = prepare_tender("s1", 1, "card", 118000, reference="tok_gw_123")

    sale = store.create_sale("C01", [item], [card], txn_id="s1")
    approval = allow_discount("s1", True, "M01", "1234", "price_match", {"M01": "1234"})

    assert sale["created"] is True
    assert approval.action == "discount_override"