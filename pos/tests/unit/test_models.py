import pytest
from pos.domain.models import Transaction, TransactionLine


def test_transaction_creation_and_str():
    txn = Transaction(
        txn_id="TXN-001",
        store_id="S001",
        till_id="T01",
        cashier_id="C01",
        business_date="2026-12-01",
        status="open",
        subtotal=236000,
        discount_total=23600,
        tax_total=32400,
        grand_total=212400,
        offline=False,
        synced_at=None,
    )
    assert txn.txn_id == "TXN-001"
    assert txn.status == "open"
    assert txn.grand_total == 212400
    assert str(txn) == "Transaction TXN-001 | open | total 212400"


def test_transaction_invalid_status():
    with pytest.raises(ValueError):
        Transaction("TXN-002", "S001", "T01", "C01", "2026-12-01", status="invalid")


def test_transaction_line_creation_and_str():
    line = TransactionLine(
        txn_id="TXN-001",
        line_no=1,
        sku_id="SKU-101",
        qty=2,
        unit_price=118000,
        line_discount_pct=10,
        tax_rate=18,
        line_total=212400,
    )
    assert line.line_no == 1
    assert line.qty == 2
    assert line.tax_rate == 18
    assert str(line) == "Line 1: SKU-101 x2 @ 118000"


def test_transaction_line_validation():
    with pytest.raises(ValueError):
        TransactionLine("TXN-001", line_no=1, sku_id="SKU-101", qty=0, unit_price=10000)

    with pytest.raises(ValueError):
        TransactionLine("TXN-001", line_no=1, sku_id="SKU-101", qty=1, unit_price=10000, tax_rate=15)
