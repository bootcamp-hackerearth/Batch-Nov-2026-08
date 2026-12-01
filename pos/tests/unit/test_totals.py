
from decimal import Decimal

from pos.domain.models import TransactionLine
from pos.domain.totals import calculate_transaction_totals


def test_calculate_transaction_totals():
    """Test gross, discount, tax and grand total calculations."""

    lines = [
        TransactionLine(
            txn_id="TXN001",
            line_no=1,
            sku_id="SKU001",
            qty=2,
            unit_price=10000,
            line_discount_pct=Decimal("10"),
            tax_rate=Decimal("18"),
            line_total=18000,
        )
    ]

    result = calculate_transaction_totals(lines)

    assert result["subtotal"] == 20000
    assert result["discount_total"] == 2000
    assert result["tax_total"] == 2746
    assert result["grand_total"] == 18000
    assert result["manager_approval_required"] is False


def test_manager_approval_for_line_discount_above_10_percent():
    """Discount above 10 percent requires manager approval."""

    lines = [
        TransactionLine(
            txn_id="TXN002",
            line_no=1,
            sku_id="SKU002",
            qty=1,
            unit_price=10000,
            line_discount_pct=Decimal("12"),
            tax_rate=Decimal("18"),
            line_total=8800,
        )
    ]

    result = calculate_transaction_totals(lines)

    assert result["discount_total"] == 1200
    assert result["manager_approval_required"] is True


def test_multiple_transaction_lines():
    """Test totals for multiple products."""

    lines = [
        TransactionLine(
            txn_id="TXN003",
            line_no=1,
            sku_id="SKU001",
            qty=2,
            unit_price=10000,
            line_discount_pct=Decimal("5"),
            tax_rate=Decimal("18"),
            line_total=19000,
        ),
        TransactionLine(
            txn_id="TXN003",
            line_no=2,
            sku_id="SKU002",
            qty=1,
            unit_price=5000,
            line_discount_pct=Decimal("0"),
            tax_rate=Decimal("5"),
            line_total=5000,
        ),
    ]

    result = calculate_transaction_totals(lines)

    assert result["subtotal"] == 25000
    assert result["discount_total"] == 1000
    assert result["grand_total"] == 24000
    assert result["manager_approval_required"] is False


def test_empty_transaction_lines():
    """An empty transaction should return zero totals."""

    result = calculate_transaction_totals([])

    assert result["subtotal"] == 0
    assert result["discount_total"] == 0
    assert result["tax_total"] == 0
    assert result["grand_total"] == 0
    assert result["manager_approval_required"] is False
