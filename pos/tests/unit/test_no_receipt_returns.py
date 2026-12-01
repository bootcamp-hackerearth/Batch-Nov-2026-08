
import pytest

from pos.domain.models import NoReceiptReturn
from pos.domain.returns import create_no_receipt_return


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
