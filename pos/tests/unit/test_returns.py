
import pytest

from pos.domain.returns import (
    calculate_refund_amount,
    create_return_line,
)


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
