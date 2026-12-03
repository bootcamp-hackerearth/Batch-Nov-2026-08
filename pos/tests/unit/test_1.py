from datetime import date, datetime, timedelta, timezone
import json
import pytest
import requests

from pos.cli import main as cli_main
from pos.domain.exceptions import (
    ApprovalRequiredError,
    OfflineLimitError,
    PciViolationError,
    ReturnRuleError,
    SyncError,
    TenderShortError,
)
from pos.domain.models import Tender, Txn, Txn_line, to_paise, to_rupees
from pos.domain.returns import return_no_receipt, return_with_receipt
from pos.domain.tenders import make_tender, validate_tender
from pos.domain.totals import calc_totals
from pos.reports.reconciliation import reconcile_till
from pos.sync.dedup import dedup_batch
from pos.sync.sync_service import iter_batches, post_batch, sync_offline
from pos.till.offline_queue import OfflineQueue
from pos.till.sale_service import SalesStore
from pos.till.void_services import void_sale


# T-01: 2 items @ 1180.00 INR with 10% discount and 18% GST
def test_t01_totals():
    item = Txn_line("t1", 1, "SKU-001", qty=2, unit_price=to_paise(1180.00), line_discount_pct=10, tax_rate=18)
    result = calc_totals([item])

    assert to_rupees(result["subtotal"]) == "2360.00"
    assert to_rupees(result["discount_total"]) == "236.00"
    assert to_rupees(result["grand_total"]) == "2124.00"
    assert to_rupees(result["tax_total"]) == "324.00"
    assert result["needs_manager_approval"] is False


# T-02: Bill is 2124.00 INR, customer pays only 2000.00 INR -> TenderShortError
def test_t02_tender_short():
    payment = [Tender("t2", 1, "cash", 200000)]

    with pytest.raises(TenderShortError, match="tender short"):
        validate_tender(212400, payment)


# T-03: Same txn_id synced twice -> accepted once, second goes to duplicates
def test_t03_duplicate_sync():
    synced_ids: set[str] = set()
    saved: list[str] = []
    batch = [{"txn_id": "tx-1"}, {"txn_id": "tx-1"}]

    result = dedup_batch(batch, synced_ids, lambda p: saved.append(p["txn_id"]))

    assert result["accepted"] == ["tx-1"]
    assert result["duplicates"] == ["tx-1"]
    assert len(saved) == 1


# T-04: Bought 2 items, tries to return 3 -> ReturnRuleError
def test_t04_return_qty_limit():
    sale = Txn("t4", "S001", "T01", "C01", date(2026, 11, 1), status="completed")
    item = Txn_line("t4", 1, "SKU-001", qty=2, unit_price=118000, line_discount_pct=10, tax_rate=18, line_total=212400)

    with pytest.raises(ReturnRuleError, match="remaining returnable quantity"):
        return_with_receipt(sale, [item], {}, [{"line_no": 1, "qty": 3}], date(2026, 11, 10))


# R-03: Receipt return after 30 days is blocked; within 30 days updates status
def test_receipt_return_window_and_status():
    sale = Txn("t4b", "S001", "T01", "C01", date(2026, 11, 1), status="completed")
    item = Txn_line("t4b", 1, "SKU-001", qty=2, unit_price=118000, line_discount_pct=10, tax_rate=18, line_total=212400)

    with pytest.raises(ReturnRuleError, match="30 day"):
        return_with_receipt(sale, [item], {}, [{"line_no": 1, "qty": 1}], date(2026, 12, 5))

    res = return_with_receipt(sale, [item], {}, [{"line_no": 1, "qty": 1}], date(2026, 11, 15))
    assert res["refund_amount"] == 106200
    assert sale.status == "partially_returned"


# T-05: No-receipt return of 1500.00 INR needs manager PIN; > 2000 daily limit blocked
def test_t05_no_receipt_pin_and_limit():
    pins = {"M01": "1234"}

    with pytest.raises(ApprovalRequiredError):
        return_no_receipt("9876543210", 150000, 0, "M01", None, pins)

    result = return_no_receipt("9876543210", 150000, 0, "M01", "1234", pins)
    assert result["refund_amount"] == 150000
    assert result["approval_log"].action == "return_no_receipt"

    with pytest.raises(ApprovalRequiredError, match="2000"):
        return_no_receipt("9876543210", 60000, 150000, "M01", "1234", pins)


# T-06: After 4 hours offline, card is blocked but cash still works; items save to JSON
def test_t06_offline_limit(tmp_path):
    qfile = tmp_path / "q.json"
    queue = OfflineQueue(str(qfile), max_txns=5000, max_hours=4)
    start = datetime(2026, 12, 1, 8, 0, tzinfo=timezone.utc)
    after_4h = start + timedelta(hours=4, minutes=1)

    queue.enqueue("tx-1", {"txn_id": "tx-1"}, ["cash"], now=start)
    assert len(queue.get_batch()) == 1

    with pytest.raises(OfflineLimitError, match="Offline limit reached"):
        queue.enqueue("tx-2", {"txn_id": "tx-2"}, ["card"], now=after_4h)

    queue.enqueue("tx-3", {"txn_id": "tx-3"}, ["cash"], now=after_4h)
    assert len(queue.get_batch()) == 2


# T-07: Sales 10,000 vs Tenders 9,950 -> 50.00 INR difference + exception row
def test_t07_reconciliation_mismatch():
    result = reconcile_till(
        "S001",
        "T01",
        date(2026, 12, 1),
        [1000000],
        [],
        [995000],
        [],
        tender_rows=[("cash", 500000), ("upi", 495000)],
    )

    assert result["difference"] == 5000
    assert result["difference_inr"] == "50.00"
    assert len(result["exceptions"]) == 1
    assert result["by_method"] == {"cash": 500000, "upi": 495000}


# T-08: Voiding a sale from yesterday is rejected; same day void works
def test_t08_void_rules():
    old_sale = Txn("t8", "S001", "T01", "C01", date(2026, 11, 30), status="completed")

    with pytest.raises(ReturnRuleError, match="another day"):
        void_sale(old_sale, date(2026, 12, 1), "M01", "1234", "other", {"M01": "1234"})

    log = void_sale(old_sale, date(2026, 11, 30), "M01", "1234", "mistake", {"M01": "1234"})
    assert old_sale.status == "voided"
    assert log.action == "void"


# F-01 + F-02 + F-05: Sale creation, idempotency, manager discount override, PCI & gift card
def test_sale_discount_and_pci():
    store = SalesStore()
    item = Txn_line("s1", 1, "SKU-001", qty=1, unit_price=118000, line_discount_pct=20, tax_rate=18)
    card = make_tender("s1", 1, "card", 94400, reference="tok_gw_123")

    with pytest.raises(ApprovalRequiredError):
        store.create_sale("C01", [item], [card], txn_id="s1")

    sale = store.create_sale(
        "C01",
        [item],
        [card],
        txn_id="s1",
        manager_id="M01",
        manager_pin="1234",
        reason_code="price_match",
        manager_pins={"M01": "1234"},
    )
    assert sale["created"] is True
    assert sale["approval_log"].action == "discount_override"

    # retry same txn_id -> idempotent
    again = store.create_sale("C01", [item], [card], txn_id="s1")
    assert again["created"] is False

    # PCI check (R-07): full 16-digit card num blocked
    with pytest.raises(PciViolationError):
        make_tender("s2", 1, "card", 10000, reference="4111222233334444")

    # gift card stores only last 4 digits
    gc = make_tender("s2", 1, "gift_card", 5000, reference="GC998877661234", gift_card_balance={"GC998877661234": 10000})
    assert gc.reference == "1234"


# Resilient requests sync client + generator + file I/O log
def test_resilient_sync_client(tmp_path, monkeypatch):
    calls = {"n": 0}

    class FakeResp:
        def raise_for_status(self) -> None:
            return None

        def json(self) -> dict:
            return {"accepted": ["off-1"], "duplicates": [], "rejected": []}

    def fake_post(url, json=None, timeout=5.0):
        calls["n"] += 1
        if calls["n"] < 2:
            raise requests.ConnectionError("net dropped")
        return FakeResp()

    monkeypatch.setattr("pos.sync.sync_service.requests.post", fake_post)

    q = OfflineQueue(str(tmp_path / "offline.json"))
    q.enqueue("off-1", {"txn_id": "off-1"}, ["cash"])
    logfile = tmp_path / "sync_log.jsonl"

    res = sync_offline(q, url="http://fake/api/v1/sync", log_path=str(logfile))
    assert calls["n"] == 2
    assert res["accepted"] == ["off-1"]
    assert q.get_batch() == []
    assert json.loads(logfile.read_text(encoding="utf-8").splitlines()[0])["accepted"] == ["off-1"]

    # check generator yields exact chunk sizes
    chunks = list(iter_batches([{"txn_id": str(i)} for i in range(5)], size=2))
    assert [len(c) for c in chunks] == [2, 2, 1]

    # if all 3 retries fail, raises SyncError
    def always_fail(url, json=None, timeout=5.0):
        raise requests.Timeout("timed out")

    monkeypatch.setattr("pos.sync.sync_service.requests.post", always_fail)
    with pytest.raises(SyncError):
        post_batch([{"txn_id": "x"}], url="http://fake/api/v1/sync")


# CLI tests (sale + reconcile + error path)
def test_cli_commands(capsys):
    assert cli_main(["sale", "--sku", "SKU-001", "--qty", "2", "--price", "118000", "--discount", "10", "--cash", "220000"]) == 0
    out = capsys.readouterr().out
    assert "Total: 2124.00 INR" in out
    assert "Change: 76.00 INR" in out

    assert cli_main(["reconcile", "--sales", "1000000", "--tenders", "995000"]) == 0
    out2 = capsys.readouterr().out
    assert "50.00 INR" in out2

    # tender short -> clean error return code 1
    assert cli_main(["sale", "--sku", "SKU-001", "--qty", "1", "--price", "118000", "--cash", "50000"]) == 1
