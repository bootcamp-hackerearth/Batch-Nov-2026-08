import pytest
from datetime import date

from pos.domain.returns import (
    calculate_refund_amount,
    create_return_line,
    validate_return_window,
)


# -------------------------------
# Refund calculation tests
# -------------------------------

def test_calculate_full_refund():
    result = calculate_refund_amount(
        original_line_total=20000,
        original_quantity=2,
        qty_returned=2,
    )

    assert result == 20000


def test_calculate_partial_refund():
    result = calculate_refund_amount(
        original_line_total=20000,
        original_quantity=2,
        qty_returned=1,
    )

    assert result == 10000


def test_return_quantity_cannot_exceed_original_quantity():
    with pytest.raises(ValueError):
        calculate_refund_amount(20000, 2, 3)


def test_return_quantity_must_be_positive():
    with pytest.raises(ValueError):
        calculate_refund_amount(20000, 2, 0)


# -------------------------------
# Return line creation tests
# -------------------------------

def test_create_return_line():
    return_line = create_return_line(
        return_id="RET001",
        original_txn_id="TXN001",
        line_no=1,
        original_line_total=20000,
        original_quantity=2,
        qty_returned=1,
    )

    assert return_line.return_id == "RET001"
    assert return_line.original_txn_id == "TXN001"
    assert return_line.qty_returned == 1
    assert return_line.refund_amount == 10000


# -------------------------------
# 30-day return window tests
# -------------------------------

def test_return_on_sale_date_is_allowed():
    validate_return_window(
        date(2026, 12, 1),
        date(2026, 12, 1),
    )


def test_return_within_30_days_is_allowed():
    validate_return_window(
        date(2026, 12, 1),
        date(2026, 12, 31),
    )


def test_return_after_30_days_is_rejected():
    with pytest.raises(ValueError, match="30 days"):
        validate_return_window(
            date(2026, 12, 1),
            date(2027, 1, 1),
        )


def test_return_before_sale_date_is_rejected():
    with pytest.raises(ValueError, match="before the sale date"):
        validate_return_window(
            date(2026, 12, 1),
            date(2026, 11, 30),
        )