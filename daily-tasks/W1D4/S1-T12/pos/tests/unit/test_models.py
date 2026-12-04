from datetime import date
from decimal import Decimal
import pytest
from pos.domain.models import Transaction, TransactionLine


def test_t01_transaction_header_and_lines():
    txn = Transaction(
        store_id="s001",
        till_id="t01",
        cashier_id="C101",
        business_date=date(2026, 12, 1),
        status="completed",
    )
    line = txn.add_line(sku_id=" sku-1180 ", qty=2, unit_price="1180.00", line_discount_pct="10", tax_rate=18)

    assert txn.store_id == "S001"
    assert txn.till_id == "T01"
    assert line.line_no == 1
    assert line.sku_id == "SKU-1180"
    assert txn.subtotal == Decimal("2360.00")
    assert txn.discount_total == Decimal("236.00")
    assert line.line_total == Decimal("2124.00")
    assert txn.grand_total == Decimal("2124.00")
    assert txn.tax_total == Decimal("324.00")
    assert txn.offline is False
    assert txn.synced_at is None


def test_transaction_and_line_validation():
    txn = Transaction("S001", "T01", "C101", date(2026, 12, 1))
    with pytest.raises(ValueError):
        Transaction("S001", "T01", "C101", date(2026, 12, 1), status="unknown")
    with pytest.raises(ValueError):
        TransactionLine(txn_id=txn.txn_id, line_no=1, sku_id="SKU-1", qty=0, unit_price=Decimal("100.00"))
    with pytest.raises(ValueError):
        TransactionLine(txn_id=txn.txn_id, line_no=1, sku_id="SKU-1", qty=1, unit_price=Decimal("100.00"), tax_rate=15)
