from decimal import Decimal

from pos.domain.models import TransactionLine
from pos.promotions.promotion_engine import apply_automatic_promotions


def create_line(sku_id, qty):
    return TransactionLine(
        txn_id="TXN001",
        line_no=1,
        sku_id=sku_id,
        qty=qty,
        unit_price=6000,
        line_discount_pct=Decimal("0"),
        tax_rate=Decimal("5"),
        line_total=qty * 6000,
    )


def test_product_based_discount():
    line = create_line("SKU003", 1)

    apply_automatic_promotions([line])

    assert line.line_discount_pct == Decimal("10")
    assert line.discount_reason == "product_promotion"


def test_quantity_based_discount():
    line = create_line("SKU002", 5)

    apply_automatic_promotions([line])

    assert line.line_discount_pct == Decimal("5")
    assert line.discount_reason == "bulk_purchase"


def test_no_discount_for_ineligible_product():
    line = create_line("SKU001", 2)

    apply_automatic_promotions([line])

    assert line.line_discount_pct == Decimal("0")
    assert line.discount_reason is None


def test_only_highest_discount_is_applied():
    line = create_line("SKU003", 5)

    apply_automatic_promotions([line])

    assert line.line_discount_pct == Decimal("10")
    assert line.discount_reason == "product_promotion"


def test_quantity_across_multiple_lines():
    line1 = create_line("SKU002", 3)
    line2 = create_line("SKU002", 2)
    line2.line_no = 2

    apply_automatic_promotions([line1, line2])

    assert line1.line_discount_pct == Decimal("5")
    assert line2.line_discount_pct == Decimal("5")