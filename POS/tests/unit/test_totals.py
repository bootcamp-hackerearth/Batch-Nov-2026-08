
import pytest
from types import SimpleNamespace
from pos.domain.totals import calculate_transaction_totals


def create_line(qty, price, discount=0, tax=0):
    return SimpleNamespace(
        qty=qty,
        unit_price=price,
        line_discount_pct=discount,
        tax_rate=tax
    )


def test_basic_totals():
    line = create_line(2, 5000)

    result = calculate_transaction_totals([line])

    assert result["subtotal"] == 10000
    assert result["discount_total"] == 0
    assert result["tax_total"] == 0
    assert result["grand_total"] == 10000


def test_discount_calculation():
    line = create_line(1, 10000, discount=10)

    result = calculate_transaction_totals([line])

    assert result["subtotal"] == 10000
    assert result["discount_total"] == 1000
    assert result["grand_total"] == 9000


def test_tax_calculation():
    line = create_line(1, 10500, tax=5)

    result = calculate_transaction_totals([line])

    assert result["tax_total"] == 500
    assert result["grand_total"] == 10500


def test_float_price_rejected():
    line = create_line(1, 100.50)

    with pytest.raises(ValueError, match="integer in paise"):
        calculate_transaction_totals([line])


def test_invalid_quantity_rejected():
    line = create_line(0, 5000)

    with pytest.raises(ValueError, match="Quantity"):
        calculate_transaction_totals([line])


def test_empty_lines_rejected():
    with pytest.raises(ValueError):
        calculate_transaction_totals([])
