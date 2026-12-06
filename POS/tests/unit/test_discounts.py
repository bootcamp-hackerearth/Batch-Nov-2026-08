
import pytest

from pos.domain.discounts import validate_discount
from pos.domain.models import TransactionLine


@pytest.fixture
def sample_lines():

    return [
        TransactionLine(
            txn_id="T001",
            line_no=1,
            sku_id="SKU001",
            qty=2,
            unit_price=10000,
            line_discount_pct=5,
            tax_rate=0,
            line_total=19000
        )
    ]


def test_valid_discount_without_approval(sample_lines):

    result = validate_discount(sample_lines)

    assert result["subtotal"] == 20000
    assert result["discount_total"] == 1000
    assert result["approval_needed"] is False


def test_discount_above_10_percent_requires_approval():

    lines = [
        TransactionLine(
            txn_id="T001",
            line_no=1,
            sku_id="SKU001",
            qty=1,
            unit_price=10000,
            line_discount_pct=15,
            tax_rate=0,
            line_total=8500
        )
    ]

    with pytest.raises(ValueError, match="Manager approval required"):
        validate_discount(lines)


def test_discount_with_manager_approval():

    lines = [
        TransactionLine(
            txn_id="T001",
            line_no=1,
            sku_id="SKU001",
            qty=1,
            unit_price=10000,
            line_discount_pct=15,
            tax_rate=0,
            line_total=8500
        )
    ]

    result = validate_discount(
        lines,
        manager_id="M001",
        reason_code="price_match",
        manager_approved=True
    )

    assert result["subtotal"] == 10000
    assert result["discount_total"] == 1500
    assert result["approval_needed"] is True


def test_missing_manager_id():

    lines = [
        TransactionLine(
            txn_id="T001",
            line_no=1,
            sku_id="SKU001",
            qty=1,
            unit_price=10000,
            line_discount_pct=15,
            tax_rate=0,
            line_total=8500
        )
    ]

    with pytest.raises(ValueError, match="Manager ID is required"):
        validate_discount(
            lines,
            reason_code="price_match",
            manager_approved=True
        )


def test_invalid_discount_reason():

    lines = [
        TransactionLine(
            txn_id="T001",
            line_no=1,
            sku_id="SKU001",
            qty=1,
            unit_price=10000,
            line_discount_pct=15,
            tax_rate=0,
            line_total=8500
        )
    ]

    with pytest.raises(ValueError, match="Invalid discount reason"):
        validate_discount(
            lines,
            manager_id="M001",
            reason_code="invalid_reason",
            manager_approved=True
        )


def test_discount_above_15_percent_requires_approval():

    lines = [
        TransactionLine(
            txn_id="T001",
            line_no=1,
            sku_id="SKU001",
            qty=2,
            unit_price=10000,
            line_discount_pct=16,
            tax_rate=0,
            line_total=18400
        )
    ]

    with pytest.raises(ValueError, match="Manager approval required"):
        validate_discount(lines)


def test_approved_discount_with_all_valid_reasons():

    valid_reasons = [
        "price_match",
        "damaged",
        "loyalty_goodwill",
        "other"
    ]

    for reason in valid_reasons:

        lines = [
            TransactionLine(
                txn_id="T001",
                line_no=1,
                sku_id="SKU001",
                qty=1,
                unit_price=10000,
                line_discount_pct=15,
                tax_rate=0,
                line_total=8500
            )
        ]

        result = validate_discount(
            lines,
            manager_id="M001",
            reason_code=reason,
            manager_approved=True
        )

        assert result["approval_needed"] is True


def test_empty_lines():

    result = validate_discount([])

    assert result["subtotal"] == 0
    assert result["discount_total"] == 0
    assert result["approval_needed"] is False
