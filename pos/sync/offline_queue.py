import json
import sqlite3

from pathlib import Path
from datetime import datetime, timezone

from pos.domain.models import Transaction, TransactionLine, Tender


DEFAULT_DB_PATH = Path(__file__).resolve().parent / "offline_queue.db"


def create_offline_queue(db_path=DEFAULT_DB_PATH):
    """Create the SQLite database and offline transaction queue."""

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS offline_transactions (
                txn_id TEXT PRIMARY KEY,
                transaction_data TEXT NOT NULL,
                lines_data TEXT NOT NULL,
                tenders_data TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL
            )
            """
        )


def store_offline_transaction(
    transaction: Transaction,
    lines: list[TransactionLine],
    tenders: list[Tender],
    db_path=DEFAULT_DB_PATH,
    
):
    """Store a completed transaction in the local offline queue."""

    if not lines:
        raise ValueError("Transaction must contain at least one line.")

    if not tenders:
        raise ValueError("Transaction must contain at least one tender.")

    if any(line.txn_id != transaction.txn_id for line in lines):
        raise ValueError("Transaction line ID does not match.")

    if any(tender.txn_id != transaction.txn_id for tender in tenders):
        raise ValueError("Tender transaction ID does not match.")

    transaction_data = {
        "txn_id": transaction.txn_id,
        "store_id": transaction.store_id,
        "till_id": transaction.till_id,
        "cashier_id": transaction.cashier_id,
        "business_date": transaction.business_date.isoformat(),
        "status": transaction.status,
        "subtotal": transaction.subtotal,
        "discount_total": transaction.discount_total,
        "tax_total": transaction.tax_total,
        "grand_total": transaction.grand_total,
        "change_given": transaction.change_given,
        "offline": True,
        "synced_at": (
            transaction.synced_at.isoformat()
            if transaction.synced_at else None
        ),
    }

    lines_data = [
        {
            "txn_id": line.txn_id,
            "line_no": line.line_no,
            "sku_id": line.sku_id,
            "qty": line.qty,
            "unit_price": line.unit_price,
            "line_discount_pct": str(line.line_discount_pct),
            "tax_rate": str(line.tax_rate),
            "line_total": line.line_total,
        }
        for line in lines
    ]

    tenders_data = [
        {
            "txn_id": tender.txn_id,
            "seq": tender.seq,
            "method": tender.method,
            "amount": tender.amount,
            "reference": tender.reference,
        }
        for tender in tenders
    ]

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            INSERT INTO offline_transactions (
                txn_id,
                transaction_data,
                lines_data,
                tenders_data,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, 'pending', ?)
            """,
            (
                transaction.txn_id,
                json.dumps(transaction_data),
                json.dumps(lines_data),
                json.dumps(tenders_data),
                datetime.now(timezone.utc).isoformat(),
            ),
        )


def get_pending_transactions(db_path=DEFAULT_DB_PATH):
    """Return transactions waiting for synchronization."""

    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute(
            """
            SELECT *
            FROM offline_transactions
            WHERE status = 'pending'
            ORDER BY created_at
            """
        ).fetchall()

    return [dict(row) for row in rows]


def update_transaction_status(
    txn_id: str,
    status: str,
    db_path=DEFAULT_DB_PATH,
):
    """Update the status of a queued transaction."""

    allowed_statuses = {"pending", "synced", "duplicate", "rejected"}

    if status not in allowed_statuses:
        raise ValueError("Invalid transaction status.")

    with sqlite3.connect(db_path) as connection:
        cursor = connection.execute(
            """
            UPDATE offline_transactions
            SET status = ?
            WHERE txn_id = ?
            """,
            (status, txn_id),
        )

        if cursor.rowcount == 0:
            raise ValueError("Transaction not found in offline queue.")
