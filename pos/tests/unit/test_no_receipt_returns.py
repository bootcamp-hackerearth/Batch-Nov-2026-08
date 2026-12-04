
import pytest

from pos.domain.models import NoReceiptReturn
from pos.domain.returns import create_no_receipt_return
from datetime import date
from pos.domain.returns import validate_no_receipt_return_limits
from datetime import datetime
def test_valid_no_receipt_return():
    result = create_no_receipt_return(
        return_id="RET001",
        customer_mobile="9876543210",
        sku_id="SKU001",
        qty_returned=2,
        refund_amount=5000,
    )

    assert isinstance(result, NoReceiptReturn)
    assert result.customer_mobile == "9876543210"
    assert result.sku_id == "SKU001"
    assert result.qty_returned == 2
    assert result.refund_amount == 5000


def test_mobile_number_is_required():
    with pytest.raises(ValueError, match="mobile number is required"):
        create_no_receipt_return(
            "RET002", "", "SKU001", 1, 1000
        )


@pytest.mark.parametrize(
    "mobile",
    ["1234567890", "987654321", "98765432101", "abcdefghij"],
)
def test_invalid_mobile_number(mobile):
    with pytest.raises(ValueError, match="valid 10-digit"):
        create_no_receipt_return(
            "RET003", mobile, "SKU001", 1, 1000
        )


def test_mobile_number_is_stripped():
    result = create_no_receipt_return(
        "RET004", " 9876543210 ", "SKU001", 1, 1000
    )

    assert result.customer_mobile == "9876543210"


def test_empty_sku_is_rejected():
    with pytest.raises(ValueError, match="Product SKU"):
        create_no_receipt_return(
            "RET005", "9876543210", " ", 1, 1000
        )


def test_zero_quantity_is_rejected():
    with pytest.raises(ValueError, match="quantity"):
        create_no_receipt_return(
            "RET006", "9876543210", "SKU001", 0, 1000
        )


def test_negative_refund_is_rejected():
    with pytest.raises(ValueError, match="Refund amount"):
        create_no_receipt_return(
            "RET007", "9876543210", "SKU001", 1, -100
        )
def create_previous_return(
    mobile="9876543210",
    amount=50000,
    return_date=date(2026, 12, 2),
):
    return NoReceiptReturn(
        return_id="RET001",
        customer_mobile=mobile,
        sku_id="SKU001",
        qty_returned=1,
        refund_amount=amount,
        created_at=datetime.now(),
        business_date=return_date,
    )


def test_return_within_daily_limit():
    previous = [
        create_previous_return(amount=50000)
    ]

    validate_no_receipt_return_limits(
        "9876543210",
        50000,
        date(2026, 12, 2),
        previous,
    )


def test_daily_limit_exactly_2000_is_allowed():
    previous = [
        create_previous_return(amount=150000)
    ]

    validate_no_receipt_return_limits(
        "9876543210",
        50000,
        date(2026, 12, 2),
        previous,
    )


def test_daily_limit_above_2000_is_rejected():
    previous = [
        create_previous_return(amount=150000)
    ]

    with pytest.raises(ValueError, match="Daily"):
        validate_no_receipt_return_limits(
            "9876543210",
            50001,
            date(2026, 12, 2),
            previous,
        )


def test_refund_above_1000_requires_manager_approval():
    with pytest.raises(ValueError, match="Manager approval"):
        validate_no_receipt_return_limits(
            "9876543210",
            100001,
            date(2026, 12, 2),
            [],
        )


def test_refund_above_1000_allowed_with_manager_approval():
    validate_no_receipt_return_limits(
        "9876543210",
        100001,
        date(2026, 12, 2),
        [],
        manager_approved=True,
    )


def test_returns_from_other_customer_do_not_count():
    previous = [
        create_previous_return(
            mobile="9123456789",
            amount=190000,
        )
    ]

    validate_no_receipt_return_limits(
        "9876543210",
        50000,
        date(2026, 12, 2),
        previous,
    )


def test_returns_from_another_day_do_not_count():
    previous = [
        create_previous_return(
            amount=190000,
            return_date=date(2026, 12, 1),
        )
    ]

    validate_no_receipt_return_limits(
        "9876543210",
        50000,
        date(2026, 12, 2),
        previous,
    )