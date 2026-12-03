
import pytest
from datetime import date
from pos.domain.models import Transaction, TransactionLine, Tender


def test_transaction_accepts_integer_paise():
    txn = Transaction(
        txn_id="T001",
        store_id="S01",
        till_id="T01",
        cashier_id="C01",
        business_date=date(2026, 12, 3),
        status="completed",
        subtotal=10000,
        discount_total=1000,
        tax_total=900,
        grand_total=9900,
        offline=False
    )
    assert txn.grand_total == 9900


def test_transaction_rejects_float_money():
    with pytest.raises(ValueError):
        Transaction(
            txn_id="T001",
            store_id="S01",
            till_id="T01",
            cashier_id="C01",
            business_date=date(2026, 12, 3),
            status="completed",
            subtotal=100.50,
            discount_total=0,
            tax_total=0,
            grand_total=100.50,
            offline=False
        )


def test_transaction_line_accepts_integer_paise():
    line = TransactionLine(
        txn_id="T001",
        line_no=1,
        sku_id="SKU01",
        qty=2,
        unit_price=5000,
        line_discount_pct=0,
        tax_rate=5,
        line_total=10000
    )
    assert line.unit_price == 5000


def test_transaction_line_rejects_float_price():
    with pytest.raises(ValueError):
        TransactionLine(
            txn_id="T001",
            line_no=1,
            sku_id="SKU01",
            qty=2,
            unit_price=50.50,
            line_discount_pct=0,
            tax_rate=5,
            line_total=10100
        )


def test_tender_accepts_integer_paise():
    tender = Tender(
        txn_id="T001",
        seq=1,
        method="cash",
        amount=10000
    )
    assert tender.amount == 10000


def test_tender_rejects_float_amount():
    with pytest.raises(ValueError):
        Tender(
            txn_id="T001",
            seq=1,
            method="cash",
            amount=100.50
        )
