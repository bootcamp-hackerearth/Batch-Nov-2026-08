
import sqlite3
from datetime import date
from decimal import Decimal
from dataclasses import replace
from datetime import date, datetime, timedelta

import pos.sync.offline_queue as offline_queue

import pytest

from pos.domain.models import Transaction, TransactionLine, Tender
from pos.sync.offline_queue import (
    create_offline_queue,
    store_offline_transaction,
    get_pending_transactions,
)


@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "test_offline.db"
    create_offline_queue(path)
    return path


@pytest.fixture
def sample_transaction():
    return Transaction(
        txn_id="TXN001",
        store_id="STORE01",
        till_id="TILL01",
        cashier_id="CASHIER01",
        business_date=date.today(),
        status="completed",
        subtotal=10000,
        discount_total=0,
        tax_total=0,
        grand_total=10000,
        offline=True,
    )


@pytest.fixture
def sample_lines():
    return [
        TransactionLine(
            txn_id="TXN001",
            line_no=1,
            sku_id="SKU001",
            qty=2,
            unit_price=5000,
            line_discount_pct=Decimal("0"),
            tax_rate=Decimal("0"),
            line_total=10000,
        )
    ]


@pytest.fixture
def sample_tenders():
    return [
        Tender(
            txn_id="TXN001",
            seq=1,
            method="cash",
            amount=10000,
        )
    ]


def test_create_offline_queue(db_path):
    with sqlite3.connect(db_path) as connection:
        result = connection.execute(
            """
            SELECT name FROM sqlite_master
            WHERE type='table' AND name='offline_transactions'
            """
        ).fetchone()

    assert result is not None


def test_store_offline_transaction(
    db_path, sample_transaction, sample_lines, sample_tenders
):
    store_offline_transaction(
        sample_transaction, sample_lines, sample_tenders, db_path
    )

    pending = get_pending_transactions(db_path)

    assert len(pending) == 1
    assert pending[0]["txn_id"] == "TXN001"
    assert pending[0]["status"] == "pending"


def test_stored_transaction_data_is_preserved(
    db_path, sample_transaction, sample_lines, sample_tenders
):
    import json

    store_offline_transaction(
        sample_transaction, sample_lines, sample_tenders, db_path
    )

    pending = get_pending_transactions(db_path)

    transaction_data = json.loads(pending[0]["transaction_data"])
    lines_data = json.loads(pending[0]["lines_data"])
    tenders_data = json.loads(pending[0]["tenders_data"])

    assert transaction_data["grand_total"] == 10000
    assert transaction_data["offline"] is True
    assert lines_data[0]["sku_id"] == "SKU001"
    assert tenders_data[0]["method"] == "cash"


def test_duplicate_transaction_is_rejected(
    db_path, sample_transaction, sample_lines, sample_tenders
):
    store_offline_transaction(
        sample_transaction, sample_lines, sample_tenders, db_path
    )

    with pytest.raises(sqlite3.IntegrityError):
        store_offline_transaction(
            sample_transaction, sample_lines, sample_tenders, db_path
        )


def test_reject_transaction_without_lines(
    db_path, sample_transaction, sample_tenders
):
    with pytest.raises(ValueError):
        store_offline_transaction(
            sample_transaction, [], sample_tenders, db_path
        )


def test_reject_transaction_without_tenders(
    db_path, sample_transaction, sample_lines
):
    with pytest.raises(ValueError):
        store_offline_transaction(
            sample_transaction, sample_lines, [], db_path
        )


def test_reject_mismatched_line_transaction_id(
    db_path, sample_transaction, sample_tenders
):
    wrong_lines = [
        TransactionLine(
            txn_id="TXN999",
            line_no=1,
            sku_id="SKU001",
            qty=1,
            unit_price=10000,
            line_discount_pct=Decimal("0"),
            tax_rate=Decimal("0"),
            line_total=10000,
        )
    ]

    with pytest.raises(ValueError):
        store_offline_transaction(
            sample_transaction, wrong_lines, sample_tenders, db_path
        )

def test_5000th_transaction_is_allowed(
    db_path, sample_transaction, sample_lines, sample_tenders
):
    store_offline_transaction(
        sample_transaction, sample_lines, sample_tenders, db_path
    )

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            "UPDATE offline_session SET transaction_count = 4999"
        )

    transaction = replace(sample_transaction, txn_id="TXN002")
    lines = [replace(sample_lines[0], txn_id="TXN002")]
    tenders = [replace(sample_tenders[0], txn_id="TXN002")]

    store_offline_transaction(transaction, lines, tenders, db_path)

    with sqlite3.connect(db_path) as connection:
        count = connection.execute(
            "SELECT transaction_count FROM offline_session"
        ).fetchone()[0]

    assert count == 5000


def test_5001st_transaction_is_rejected(
    db_path, sample_transaction, sample_lines, sample_tenders
):
    store_offline_transaction(
        sample_transaction, sample_lines, sample_tenders, db_path
    )

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            "UPDATE offline_session SET transaction_count = 5000"
        )

    transaction = replace(sample_transaction, txn_id="TXN002")
    lines = [replace(sample_lines[0], txn_id="TXN002")]
    tenders = [replace(sample_tenders[0], txn_id="TXN002")]

    with pytest.raises(ValueError):
        store_offline_transaction(transaction, lines, tenders, db_path)


def test_offline_payment_restrictions_at_exactly_4_hours(
    db_path, sample_transaction, sample_lines, sample_tenders
):
    start_time = datetime(2026, 12, 2, 8, 0, 0)

    # Start the offline session with a cash transaction.
    store_offline_transaction(
        sample_transaction,
        sample_lines,
        sample_tenders,
        db_path,
        now=start_time,
    )

    transaction = replace(sample_transaction, txn_id="TXN002")
    lines = [replace(sample_lines[0], txn_id="TXN002")]

    # Card payment must be rejected after the time limit.
    card_tenders = [
        replace(
            sample_tenders[0],
            txn_id="TXN002",
            method="card",
            reference="CARD-REF-001",
        )
    ]

    with pytest.raises(ValueError):
        store_offline_transaction(
            transaction,
            lines,
            card_tenders,
            db_path,
            now=start_time + timedelta(hours=4,minutes=1),
        )

    # Cash payment must still be allowed.
    cash_transaction = replace(sample_transaction, txn_id="TXN003")
    cash_lines = [replace(sample_lines[0], txn_id="TXN003")]
    cash_tenders = [replace(sample_tenders[0], txn_id="TXN003")]

    store_offline_transaction(
        cash_transaction,
        cash_lines,
        cash_tenders,
        db_path,
        now=start_time + timedelta(hours=4,minutes=1),
    )


def test_offline_session_persists_after_queue_reinitialization(
    db_path, sample_transaction, sample_lines, sample_tenders
):
    store_offline_transaction(
        sample_transaction, sample_lines, sample_tenders, db_path
    )

    create_offline_queue(db_path)

    with sqlite3.connect(db_path) as connection:
        session = connection.execute(
            """
            SELECT transaction_count, active
            FROM offline_session
            """
        ).fetchone()

    assert session == (1, 1)