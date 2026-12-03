
import pytest
from pos.domain.sales import create_sale
from pos.domain.models import TransactionLine, Tender


def test_create_sale_with_integer_paise():
    lines = [
        TransactionLine(
            txn_id="T001",
            line_no=1,
            sku_id="SKU01",
            qty=2,
            unit_price=5000,
            line_discount_pct=0,
            tax_rate=0,
            line_total=10000
        )
    ]

    tenders = [
        Tender(
            txn_id="T001",
            seq=1,
            method="cash",
            amount=10000
        )
    ]

    sale = create_sale("T001", lines, tenders)

    assert sale["subtotal"] == 10000
    assert sale["grand_total"] == 10000
    assert sale["change"] == 0
    assert sale["status"] == "completed"


def test_sale_rejects_insufficient_payment():
    lines = [
        TransactionLine(
            txn_id="T002",
            line_no=1,
            sku_id="SKU02",
            qty=1,
            unit_price=10000,
            line_discount_pct=0,
            tax_rate=0,
            line_total=10000
        )
    ]

    tenders = [
        Tender(
            txn_id="T002",
            seq=1,
            method="cash",
            amount=5000
        )
    ]

    with pytest.raises(ValueError):
        create_sale("T002", lines, tenders)


def test_sale_rejects_empty_lines():
    with pytest.raises(ValueError):
        create_sale("T003", [], [])
