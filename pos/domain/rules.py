"""Business rules R-01, R-02 and R-03 as checks that raise custom exceptions."""
from __future__ import annotations

from datetime import date

from pos import config
from pos.domain.models import TransactionLine
from pos.domain.totals import calculate_totals
from pos.exceptions import (LineDiscountLimitExceeded, ReturnWindowExpired,
                            TotalDiscountLimitExceeded)

RETURN_WINDOW_DAYS = 30  # R-03


def ensure_line_discounts(lines: list[TransactionLine]) -> None:
    """R-01: raise if any line discount is above the cashier limit."""
    limit = config.LINE_DISCOUNT_LIMIT_PCT
    for line in lines:
        if line.line_discount_pct > limit:
            raise LineDiscountLimitExceeded(line.line_no, line.line_discount_pct, limit)


def ensure_total_discount(lines: list[TransactionLine]) -> None:
    """R-02: raise if the total discount is above the cashier limit."""
    limit = config.TOTAL_DISCOUNT_LIMIT_PCT
    totals = calculate_totals(lines)
    if totals["discount_total"] > totals["subtotal"] * limit / 100:
        raise TotalDiscountLimitExceeded(totals["discount_total"], totals["subtotal"], limit)


def ensure_return_window(business_date: date, return_date: date) -> None:
    """R-03: raise if the sale is older than the return window."""
    days = (return_date - business_date).days
    if days > RETURN_WINDOW_DAYS:
        raise ReturnWindowExpired(days, RETURN_WINDOW_DAYS)