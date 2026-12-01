
from datetime import date
from decimal import Decimal

from pos.domain.models import Transaction, TransactionLine, Tender
from pos.sync.offline_queue import (
    create_offline_queue,
    store_offline_transaction,
    get_pending_transactions,
)
from pos.sync.sync_service import synchronize_pending_transactions


def create_sample_transaction():
    transaction = Transaction(
        txn_id="TXN100",
        store_id=1,
        till_id=1,
        cashier_id=101,
        business_date=date(2026, 12, 1),
        status="completed",
        subtotal=10000,
        discount_total=0,
        tax_total=0,
        grand_total=10000,
        offline=True,
        synced_at=None,
    )

    lines = [
        TransactionLine(
            txn_id="TXN100",
            line_no=1,
            sku_id="SKU001",
            qty=2,
            unit_price=5000,
            line_discount_pct=Decimal("0"),
            tax_rate=Decimal("0"),
            line_total=10000,
        )
    ]

    tenders = [
        Tender(
            txn_id="TXN100",
            seq=1,
            method="cash",
            amount=10000,
            reference=None,
        )
    ]

    return transaction, lines, tenders


def test_sync_pending_transaction(tmp_path):
    db_path = tmp_path / "offline.db"
    create_offline_queue(db_path)

    transaction, lines, tenders = create_sample_transaction()

    store_offline_transaction(
        transaction, lines, tenders, db_path
    )

    sent_transactions = []

    def send_to_central(transaction, lines, tenders):
        sent_transactions.append(transaction.txn_id)

    result = synchronize_pending_transactions(
        existing_ids=set(),
        send_to_central=send_to_central,
        db_path=db_path,
    )

    assert result["synced"] == ["TXN100"]
    assert sent_transactions == ["TXN100"]
    assert get_pending_transactions(db_path) == []


def test_duplicate_transaction_is_not_sent(tmp_path):
    db_path = tmp_path / "offline.db"
    create_offline_queue(db_path)

    transaction, lines, tenders = create_sample_transaction()

    store_offline_transaction(
        transaction, lines, tenders, db_path
    )

    sent_transactions = []

    def send_to_central(transaction, lines, tenders):
        sent_transactions.append(transaction.txn_id)

    result = synchronize_pending_transactions(
        existing_ids={"TXN100"},
        send_to_central=send_to_central,
        db_path=db_path,
    )

    assert result["duplicates"] == ["TXN100"]
    assert sent_transactions == []
    assert get_pending_transactions(db_path) == []
