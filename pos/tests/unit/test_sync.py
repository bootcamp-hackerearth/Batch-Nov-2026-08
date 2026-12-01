
from datetime import date
from decimal import Decimal

import pytest

from pos.domain.models import Transaction, TransactionLine, Tender

from pos.sync.deduplication import deduplicate_sync_batch

def create_transaction(txn_id="TXN001"):
    return Transaction(
        txn_id=txn_id,
        store_id="STORE01",
        till_id="TILL01",
        cashier_id="CASHIER01",
        business_date=date(2026, 12, 1),
        status="completed",
        subtotal=10000,
        discount_total=0,
        tax_total=0,
        grand_total=10000,
        offline=True,
    )


def create_line(txn_id="TXN001"):
    return TransactionLine(
        txn_id=txn_id,
        line_no=1,
        sku_id="SKU001",
        qty=1,
        unit_price=10000,
        line_discount_pct=Decimal("0"),
        tax_rate=Decimal("0"),
        line_total=10000,
    )


def create_tender(txn_id="TXN001"):
    return Tender(
        txn_id=txn_id,
        seq=1,
        method="cash",
        amount=10000,
    )


def test_accept_new_valid_transaction():
    transaction = create_transaction()

    result = deduplicate_sync_batch(
        [transaction],
        [create_line()],
        [create_tender()],
        set(),
    )

    assert len(result["accepted"]) == 1
    assert result["duplicates"] == []
    assert result["rejected"] == []


def test_skip_existing_transaction():
    transaction = create_transaction()

    result = deduplicate_sync_batch(
        [transaction],
        [create_line()],
        [create_tender()],
        {"TXN001"},
    )

    assert result["accepted"] == []
    assert result["duplicates"] == ["TXN001"]
    assert result["rejected"] == []


def test_reject_transaction_with_incorrect_totals():
    transaction = create_transaction()
    transaction.grand_total = 12000

    result = deduplicate_sync_batch(
        [transaction],
        [create_line()],
        [create_tender()],
        set(),
    )

    assert result["accepted"] == []
    assert len(result["rejected"]) == 1
    assert result["rejected"][0]["txn_id"] == "TXN001"


def test_reject_transaction_without_lines():
    transaction = create_transaction()

    result = deduplicate_sync_batch(
        [transaction],
        [],
        [create_tender()],
        set(),
    )

    assert result["accepted"] == []
    assert len(result["rejected"]) == 1


def test_reject_transaction_without_tenders():
    transaction = create_transaction()

    result = deduplicate_sync_batch(
        [transaction],
        [create_line()],
        [],
        set(),
    )

    assert result["accepted"] == []
    assert len(result["rejected"]) == 1


def test_input_data_is_not_modified():
    transaction = create_transaction()
    line = create_line()
    tender = create_tender()

    transactions = [transaction]
    lines = [line]
    tenders = [tender]
    existing_ids = set()

    deduplicate_sync_batch(
        transactions,
        lines,
        tenders,
        existing_ids,
    )

    assert transactions == [transaction]
    assert lines == [line]
    assert tenders == [tender]
    assert existing_ids == set()
def test_duplicate_transaction_within_same_batch():
    transaction1 = create_transaction("TXN001")
    transaction2 = create_transaction("TXN001")

    result = deduplicate_sync_batch(
        [transaction1, transaction2],
        [
            create_line("TXN001"),
        ],
        [
            create_tender("TXN001"),
        ],
        set(),
    )

    assert result["accepted"] == ["TXN001"]
    assert result["duplicates"] == ["TXN001"]
    assert result["rejected"] == []