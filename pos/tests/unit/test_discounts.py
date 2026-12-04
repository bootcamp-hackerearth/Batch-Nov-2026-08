
from decimal import Decimal

import pytest

from pos.domain.models import TransactionLine
from pos.domain.discounts import (
    validate_cashier_discount,
    calculate_line_discount,
    validate_discount_approval,
)


# --------------------------------
# Existing cashier discount tests
# --------------------------------

def test_valid_discount():
    validate_cashier_discount(Decimal("10"))


def test_calculate_ten_percent_discount():
    result = calculate_line_discount(
        100000,
        Decimal("10"),
    )

    assert result == 10000


def test_calculate_five_percent_discount():
    result = calculate_line_discount(
        100000,
        Decimal("5"),
    )

    assert result == 5000


def test_reject_discount_above_ten_percent():
    with pytest.raises(ValueError):
        validate_cashier_discount(Decimal("12"))


def test_reject_negative_discount():
    with pytest.raises(ValueError):
        validate_cashier_discount(Decimal("-5"))


def test_reject_negative_line_amount():
    with pytest.raises(ValueError):
        calculate_line_discount(-1000, Decimal("5"))


# --------------------------------
# Helper function for approval tests
# --------------------------------

def create_line(line_no, unit_price, discount_pct):
    return TransactionLine(
        txn_id="TXN001",
        line_no=line_no,
        sku_id=f"SKU{line_no}",
        qty=1,
        unit_price=unit_price,
        line_discount_pct=Decimal(discount_pct),
        tax_rate=Decimal("0"),
        line_total=unit_price,
    )


# --------------------------------
# R-01: 10% line discount limit
# --------------------------------

def test_line_discount_exactly_ten_percent_needs_no_approval():
    lines = [create_line(1, 10000, "10")]

    validate_discount_approval(lines)


def test_line_discount_above_ten_percent_requires_approval():
    lines = [create_line(1, 10000, "12")]

    with pytest.raises(ValueError, match="Manager approval"):
        validate_discount_approval(lines)


def test_line_discount_above_ten_percent_allowed_with_approval():
    lines = [create_line(1, 10000, "12")]

    validate_discount_approval(
        lines,
        manager_approved=True,
    )


# --------------------------------
# R-02: 15% total discount limit
# --------------------------------

def test_total_discount_exactly_fifteen_percent_needs_no_approval():
    lines = [create_line(1, 10000, "10")]

    validate_discount_approval(
        lines,
        bill_discount_pct=Decimal("5"),
    )


def test_total_discount_above_fifteen_percent_requires_approval():
    lines = [create_line(1, 10000, "10")]

    with pytest.raises(ValueError, match="Manager approval"):
        validate_discount_approval(
            lines,
            bill_discount_pct=Decimal("6"),
        )


def test_total_discount_above_fifteen_percent_allowed_with_approval():
    lines = [create_line(1, 10000, "10")]

    validate_discount_approval(
        lines,
        manager_approved=True,
        bill_discount_pct=Decimal("6"),
    )


# --------------------------------
# Bill-level discount approval tests
# --------------------------------

def test_bill_discount_above_fifteen_percent_requires_approval():
    lines = [create_line(1, 10000, "0")]

    with pytest.raises(ValueError, match="Manager approval"):
        validate_discount_approval(
            lines,
            bill_discount_pct=Decimal("16"),
        )


def test_bill_discount_above_fifteen_percent_allowed_with_approval():
    lines = [create_line(1, 10000, "0")]

    validate_discount_approval(
        lines,
        manager_approved=True,
        bill_discount_pct=Decimal("16"),
    )
