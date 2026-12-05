from datetime import date, timedelta

import pytest

from pos.domain.discounts import check_discounts
from pos.domain.models import TransactionLine
from pos.domain.returns import create_return
from pos.domain.rules import (RETURN_WINDOW_DAYS, ensure_line_discounts,
                              ensure_return_window, ensure_total_discount)
from pos.exceptions import (LineDiscountLimitExceeded, PosError,
                            ReturnWindowExpired, TotalDiscountLimitExceeded)


def lines_with(pct):
    return [TransactionLine('a', 1, 'SKU001', 2, 118000, pct, 18)]


# ---- R-01 -------------------------------------------------------------------

@pytest.mark.parametrize("pct", [0, 5, 10])
def test_r01_discount_within_limit_does_not_raise(pct):
    ensure_line_discounts(lines_with(pct))


def test_r01_discount_above_limit_raises():
    with pytest.raises(LineDiscountLimitExceeded) as info:
        ensure_line_discounts(lines_with(12))
    error = info.value
    assert (error.line_no, error.pct, error.limit) == (1, 12, 10)
    assert error.rule == "R-01"
    assert error.status_code == 403
    assert str(error) == ("R-01: line 1 discount 12% is above the 10% limit; "
                          "manager approval required")


# ---- R-02 -------------------------------------------------------------------

def test_r02_total_discount_within_limit_does_not_raise():
    ensure_total_discount(lines_with(10))


def test_r02_total_discount_above_limit_raises():
    with pytest.raises(TotalDiscountLimitExceeded) as info:
        ensure_total_discount(lines_with(20))
    error = info.value
    assert error.rule == "R-02"
    assert error.status_code == 403
    assert "R-02: total discount 472.00 is above 15% of the subtotal 2360.00" in str(error)


# ---- R-03 -------------------------------------------------------------------

@pytest.mark.parametrize("days", [0, 29, RETURN_WINDOW_DAYS])
def test_r03_inside_window_does_not_raise(days):
    sold = date(2026, 12, 2)
    ensure_return_window(sold, sold + timedelta(days=days))


def test_r03_outside_window_raises():
    sold = date(2026, 12, 2)
    with pytest.raises(ReturnWindowExpired) as info:
        ensure_return_window(sold, sold + timedelta(days=31))
    error = info.value
    assert (error.days, error.limit) == (31, 30)
    assert error.rule == "R-03"
    assert error.status_code == 422
    assert str(error) == "R-03: the sale is 31 days old; returns are allowed within 30 days"


# ---- the exception family ---------------------------------------------------

@pytest.mark.parametrize("error_class", [LineDiscountLimitExceeded,
                                         TotalDiscountLimitExceeded,
                                         ReturnWindowExpired])
def test_rule_errors_are_pos_errors(error_class):
    assert issubclass(error_class, PosError)
    assert issubclass(error_class, Exception)


def test_one_except_clause_catches_every_rule_error():
    caught = []
    for check in (lambda: ensure_line_discounts(lines_with(12)),
                  lambda: ensure_total_discount(lines_with(20)),
                  lambda: ensure_return_window(date(2026, 1, 1), date(2026, 12, 1))):
        try:
            check()
        except PosError as error:
            caught.append(error.rule)
    assert caught == ["R-01", "R-02", "R-03"]


# ---- the functions the API will call turn the errors into results ------------

def test_check_discounts_reports_the_detail():
    result = check_discounts('a', lines_with(12))
    assert result["allowed"] is False
    assert result["error"] == "manager approval required"
    assert result["detail"].startswith("R-01")


def test_create_return_reports_the_detail(completed_txn, line):
    late = completed_txn.business_date + timedelta(days=31)
    result = create_return(completed_txn, [line], {}, [{"line_no": 1, "qty": 1}], late, 'r1')
    assert result["error"] == "older than 30 days"
    assert result["detail"].startswith("R-03")