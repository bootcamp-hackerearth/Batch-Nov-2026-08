from datetime import date, datetime, timedelta, timezone
import pytest

from pos.domain.exceptions import (
    ApprovalRequiredError,
    OfflineLimitError,
    ReturnRuleError,
    TenderShortError,
)
from pos.domain.models import Tender, Txn, Txn_line, to_paise, to_rupees
from pos.domain.returns import return_no_receipt, return_with_receipt
from pos.domain.tenders import validate_tender
from pos.domain.totals import calc_totals
from pos.reports.reconciliation import reconcile_till
from pos.sync.dedup import dedup_batch
from pos.till.offline_queue import OfflineQueue
from pos.till.void_services import void_sale

@pytest.fixture
def tx1():
    return Txn_line("t1", 1,"SKU-001", qty=2, unit_price=to_paise(1180.00), line_discount_pct=10, tax_rate=18)

# T-01:testing out txlines and totals using pytest
def test_t01_totals():
    item=Txn_line("t1", 1,"SKU-001", qty=2, unit_price=to_paise(1180.00), line_discount_pct=10, tax_rate=18)
    result=calc_totals([item])  #it calcultate subtotal,disc_total,tax,grand total

    assert to_rupees(result["subtotal"])=="2360.00"
    assert to_rupees(result["discount_total"])=="236.00"
    assert to_rupees(result["grand_total"])=="2124.00"
    assert to_rupees(result["tax_total"])=="324.00"
    assert result["needs_approval"] is False


# T-02: tender is short it should fail
def test_t02_tender_short():
    payment=[Tender("t2", 1,"cash", 200000)]

    #should raise this error if the validate tender tender short exception
    with pytest.raises(TenderShortError, match="tender short"):
        validate_tender(220000, payment)


# T-03: same bill synced twice goes to duplicates
def test_t03_duplicate_sync():
    line=Txn_line("tx-1", 1,"SKU-001", qty=1, unit_price=118000, tax_rate=18)
    txn_data={"txn_id":"tx-1","lines": [line],"grand_total": 118000}

    # pass same bill twice -> 2nd should go to duplicates
    result=dedup_batch([txn_data, txn_data], set())

    assert result["accepted"]==["tx-1"]
    assert result["duplicates"]==['tx-1']
    assert result["rejected"]==[]


# T-04: bought 2, cant return 3
def test_t04_return_qty_limit():
    sale=Txn("t4","S001","T01","C01", date(2026, 11, 1), status="completed")
    item=Txn_line("t4", 1,"SKU-001", qty=2, unit_price=118000, line_discount_pct=10, tax_rate=18, line_total=212400)

    with pytest.raises(ReturnRuleError, match="beyond 30 day return period"):
        return_with_receipt(sale, [item], {}, [{"line_no": 1,"qty": 1}], date(2026, 12, 10))


# T-05: no reciept >1000 needs pin, >2000 day limit blocked
def test_t05_no_receipt_pin_and_limit():
    # no pin -> fails
    with pytest.raises(ApprovalRequiredError):
        return_no_receipt("9876543210", 150000, 0,"M01", None)

    # valid pin works
    result=return_no_receipt("9876543210", 150000, 0,"M01","1234")
    assert result["refund_amount"]==150000
    assert result["approval_log"].action=="return_no_receipt"

    # 1500 + 600 = 2100 -> past 2000 daily cap
    with pytest.raises(ApprovalRequiredError, match="2000"):
        return_no_receipt("9876543210", 60000, 150000,"M01","1234")


# T-06: after 4 hrs offline, card blocked but cash still works
def test_t06_offline_limit(tmp_path):
    # tmp_path gives temp json so real data stays clean
    queue=OfflineQueue(str(tmp_path/"q.json"), max_txns=5000, max_hours=4)
    start=datetime(2026, 12, 1, 8, 0, tzinfo=timezone.utc)
    after_4h=start+timedelta(hours=4, minutes=1)  # 4h 1m later -> past limit

    queue.enqueue("tx-1", {"txn_id":"tx-1"}, ["cash"], now=start)
    assert len(queue.get_batch())==1

    # card blocked after 4 hrs
    with pytest.raises(OfflineLimitError, match="Offline limit reached"):
        queue.enqueue("tx-2", {"txn_id":"tx-2"}, ["card"], now=after_4h)

    # cash still works even after 4 hrs
    queue.enqueue("tx-3", {"txn_id":"tx-3"}, ["cash"], now=after_4h)
    assert len(queue.get_batch())==2


# T-07: 10000 sales vs 9950 tenders -> 50 diff in exceptions
def test_t07_reconciliation_mismatch():
    result=reconcile_till("S001","T01", date(2026, 12, 1), [1000000], [], [995000], [])
    assert result["difference"]==5000
    assert result["difference_inr"]=="50.00"
    assert len(result["exceptions"])==1


# T-08: cant void yesterdays bill, same day works
def test_t08_void_rules():
    old_sale=Txn("t8","S001","T01","C01", date(2026, 11, 30), status="completed")
    with pytest.raises(ReturnRuleError, match="another day"):
        void_sale(old_sale, date(2026, 12, 1),"M01","1234","other")

    log=void_sale(old_sale, date(2026, 11, 30),"M01","1234","mistake")
    assert old_sale.status=="voided"
    assert log.action=="void"


#add tests for sync retry, sale flow and pci card check later
