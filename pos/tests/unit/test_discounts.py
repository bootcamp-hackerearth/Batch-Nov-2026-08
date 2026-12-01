
from decimal import Decimal
import pytest

from pos.domain.discounts import (
    validate_cashier_discount,
    calculate_line_discount,
)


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
