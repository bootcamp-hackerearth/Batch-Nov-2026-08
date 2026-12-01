
from datetime import date
from decimal import Decimal

import pytest

from pos.domain.models import Transaction, TransactionLine
from pos.domain.returns import validate_return_receipt


def create_transaction():
    return Transaction(
        txn_id="TXN001",
        store_id="STORE01",
        till_id="TILL01",
        cashier_id="CASHIER01",
        business_date=date(2026, 12, 1),
        status="completed",
        subtotal=10000,
        discount_total=0,
        tax_total=0,
        grand_total=10000,
        offline=False,
    )


def create_line(txn_id="TXN001"):
    return TransactionLine(
        txn_id=txn_id,
        line_no=1,
        sku_id="SKU001",
        qty=2,
        unit_price=5000,
        line_discount_pct=Decimal("0"),
        tax_rate=Decimal("0"),
        line_total=10000,
    )


def test_accept_valid_return_receipt():
    transaction = create_transaction()

    validate_return_receipt(
        transaction,
        "TXN001",
        [create_line()],
    )


def test_reject_missing_original_receipt():
    with pytest.raises(ValueError):
        validate_return_receipt(
            None,
            "TXN001",
            [create_line()],
        )


def test_reject_wrong_transaction_id():
    transaction = create_transaction()

    with pytest.raises(ValueError):
        validate_return_receipt(
            transaction,
            "TXN002",
            [create_line()],
        )


def test_reject_receipt_without_lines():
    transaction = create_transaction()

    with pytest.raises(ValueError):
        validate_return_receipt(
            transaction,
            "TXN001",
            [],
        )


def test_reject_line_from_another_transaction():
    transaction = create_transaction()

    with pytest.raises(ValueError):
        validate_return_receipt(
            transaction,
            "TXN001",
            [create_line("TXN002")],
        )
