from datetime import date, timedelta

import pytest

from pos.domain.models import Transaction, TransactionLine
from pos.domain.returns import create_return, create_return_no_receipt
from pos.domain.voids import void_sale


def make_return(txn, line, request, already=None, return_date=date(2026, 12, 5)):
    return create_return(txn, [line], already or {}, request, return_date, 'r1')


# ---- F-03 returns with receipt -------------------------------------------

def test_return_with_receipt_ok(completed_txn, line):
    result = make_return(completed_txn, line, [{"line_no": 1, "qty": 1}])
    assert result["valid"] is True
    assert result["return_lines"][0].qty_returned == 1
    assert result["return_lines"][0].refund_amount == 106200     # half of 2124.00


def test_t04_quantity_over_sold(completed_txn, line):
    result = make_return(completed_txn, line, [{"line_no": 1, "qty": 3}])
    assert result["error"] == "quantity exceeds sold"


@pytest.mark.parametrize("already, qty, error", [
    ({1: 1}, 1, None),
    ({1: 1}, 2, "quantity exceeds sold"),
    ({1: 2}, 1, "quantity exceeds sold"),
])
def test_already_returned_is_subtracted(completed_txn, line, already, qty, error):
    result = make_return(completed_txn, line, [{"line_no": 1, "qty": qty}], already)
    assert result["error"] == error


@pytest.mark.parametrize("days, error", [(0, None), (30, None), (31, "older than 30 days")])
def test_return_window_r03(completed_txn, line, days, error):
    return_date = completed_txn.business_date + timedelta(days=days)
    result = make_return(completed_txn, line, [{"line_no": 1, "qty": 1}],
                         return_date=return_date)
    assert result["error"] == error


@pytest.mark.parametrize("request_lines, error", [
    ([], "no lines to return"),
    ([{"line_no": 9, "qty": 1}], "line not found"),
    ([{"line_no": 1, "qty": 0}], "qty must be 1 or more"),
])
def test_bad_return_requests(completed_txn, line, request_lines, error):
    assert make_return(completed_txn, line, request_lines)["error"] == error


# ---- F-04 returns without receipt ----------------------------------------

def no_receipt(price, returned_today=0, manager=False, mobile='9876543210'):
    item = TransactionLine('r1', 1, 'SKU001', 1, price, 0, 18)
    extra = {"manager_id": "M01", "manager_pin": "1234"} if manager else {}
    return create_return_no_receipt(mobile, [item], returned_today, 'r1', **extra)


def test_t05_no_receipt_1500_needs_manager():
    assert no_receipt(150000)["error"] == "manager approval required"


def test_t05_no_receipt_1500_with_manager_is_created():
    result = no_receipt(150000, manager=True)
    assert result["valid"] is True
    assert result["refund_amount"] == 150000
    assert result["return_lines"][0].original_txn_id is None
    assert result["approval"].action == "return_no_receipt"


@pytest.mark.parametrize("price, returned_today, manager, error", [
    (100000, 0, False, None),                               # exactly 1,000: no manager
    (100100, 0, False, "manager approval required"),        # just above 1,000
    (100100, 0, True, None),
    (100000, 100000, False, None),                          # day total exactly 2,000
    (100100, 100000, True, "daily limit reached"),          # day total above 2,000
])
def test_no_receipt_boundaries_r04(price, returned_today, manager, error):
    assert no_receipt(price, returned_today, manager)["error"] == error


def test_no_receipt_needs_mobile_number():
    assert no_receipt(100000, mobile='')["error"] == "mobile number required"


def test_no_receipt_needs_lines():
    result = create_return_no_receipt('9876543210', [], 0, 'r1')
    assert result["error"] == "no lines to return"


# ---- F-09 void ------------------------------------------------------------

def test_void_same_day_by_manager(completed_txn):
    result = void_sale(completed_txn, date(2026, 12, 2), 'M01', '1234', 'wrong_entry')
    assert result["valid"] is True
    assert result["status"] == "voided"
    assert result["approval"].action == "void"
    assert completed_txn.status == "completed"      # the function only decides


def test_t08_void_from_previous_day(completed_txn):
    result = void_sale(completed_txn, date(2026, 12, 3), 'M01', '1234', 'wrong_entry')
    assert result["valid"] is False
    assert result["error"] == "not the same business day"


def test_void_needs_a_manager(completed_txn):
    assert void_sale(completed_txn, date(2026, 12, 2))["error"] == "manager required"


def test_only_completed_sales_can_be_voided():
    already = Transaction('a', 'S001', 'T01', 'C01', date(2026, 12, 2), status='voided')
    result = void_sale(already, date(2026, 12, 2), 'M01', '1234')
    assert result["error"] == "only a completed sale can be voided"