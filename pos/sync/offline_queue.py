
import json
import sqlite3

from pathlib import Path
from datetime import date, datetime, timezone, timedelta

from pos.config import OFFLINE_MAX_TXNS, OFFLINE_MAX_HOURS
from pos.domain.models import (
    Transaction,
    TransactionLine,
    Tender,
    NoReceiptReturn,
)


DEFAULT_DB_PATH = Path(__file__).resolve().parent / "offline_queue.db"


def create_offline_queue(db_path=DEFAULT_DB_PATH):
    """Create offline transaction, session, and return tables."""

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

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS offline_session (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                started_at TEXT NOT NULL,
                transaction_count INTEGER NOT NULL DEFAULT 0,
                active INTEGER NOT NULL DEFAULT 1
            )
            """
        )

        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS no_receipt_returns (
                return_id TEXT PRIMARY KEY,
                customer_mobile TEXT NOT NULL,
                sku_id TEXT NOT NULL,
                qty_returned INTEGER NOT NULL,
                refund_amount INTEGER NOT NULL,
                business_date TEXT NOT NULL,
                till_id TEXT,
                created_at TEXT NOT NULL
            )
            """
        )


def close_offline_session(db_path=DEFAULT_DB_PATH):
    """Close the active offline session after connectivity returns."""

    create_offline_queue(db_path)

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            UPDATE offline_session
            SET active = 0
            WHERE id = 1
            """
        )


def get_offline_session(db_path=DEFAULT_DB_PATH):
    """Return the current offline session details."""

    create_offline_queue(db_path)

    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row

        row = connection.execute(
            """
            SELECT *
            FROM offline_session
            WHERE id = 1
            """
        ).fetchone()

    return dict(row) if row else None


def store_offline_transaction(
    transaction: Transaction,
    lines: list[TransactionLine],
    tenders: list[Tender],
    db_path=DEFAULT_DB_PATH,
    now=None,
):
    """Store a transaction while enforcing offline session limits."""

    if not lines:
        raise ValueError("Transaction must contain at least one line.")

    if not tenders:
        raise ValueError("Transaction must contain at least one tender.")

    if any(line.txn_id != transaction.txn_id for line in lines):
        raise ValueError("Transaction line ID does not match.")

    if any(tender.txn_id != transaction.txn_id for tender in tenders):
        raise ValueError("Tender transaction ID does not match.")

    current_time = now or datetime.now(timezone.utc)

    if current_time.tzinfo is None:
        current_time = current_time.replace(tzinfo=timezone.utc)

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

    create_offline_queue(db_path)

    with sqlite3.connect(db_path) as connection:
        session = connection.execute(
            """
            SELECT started_at, transaction_count, active
            FROM offline_session
            WHERE id = 1
            """
        ).fetchone()

        # Start a new offline session if there is no active session.
        if session is None or session[2] == 0:
            connection.execute(
                """
                INSERT OR REPLACE INTO offline_session (
                    id, started_at, transaction_count, active
                )
                VALUES (1, ?, 0, 1)
                """,
                (current_time.isoformat(),),
            )
            started_at = current_time
            transaction_count = 0

        else:
            started_at = datetime.fromisoformat(session[0])
            transaction_count = session[1]

            if started_at.tzinfo is None:
                started_at = started_at.replace(tzinfo=timezone.utc)

        elapsed = current_time - started_at

        if elapsed >= timedelta(hours=OFFLINE_MAX_HOURS):
            raise ValueError(
                "Offline time limit exceeded. Reconnect to continue sales."
            )

        if transaction_count >= OFFLINE_MAX_TXNS:
            raise ValueError(
                "Offline transaction limit exceeded. Reconnect to continue sales."
            )

        # Insert transaction and increment session count atomically.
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
                current_time.isoformat(),
            ),
        )

        connection.execute(
            """
            UPDATE offline_session
            SET transaction_count = transaction_count + 1
            WHERE id = 1
            """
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


def get_customer_no_receipt_returns(
    customer_mobile: str,
    business_date: date,
    db_path=DEFAULT_DB_PATH,
) -> list[NoReceiptReturn]:
    """Retrieve a customer's no-receipt returns for a business date."""

    create_offline_queue(db_path)

    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute(
            """
            SELECT *
            FROM no_receipt_returns
            WHERE customer_mobile = ?
              AND business_date = ?
            """,
            (customer_mobile, business_date.isoformat()),
        ).fetchall()

    return [
        NoReceiptReturn(
            return_id=row["return_id"],
            customer_mobile=row["customer_mobile"],
            sku_id=row["sku_id"],
            qty_returned=row["qty_returned"],
            refund_amount=row["refund_amount"],
            created_at=datetime.fromisoformat(row["created_at"]),
            till_id=row["till_id"],
            business_date=date.fromisoformat(row["business_date"]),
        )
        for row in rows
    ]


def store_no_receipt_return(
    return_item: NoReceiptReturn,
    db_path=DEFAULT_DB_PATH,
):
    """Store a validated no-receipt return in SQLite."""

    create_offline_queue(db_path)

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            INSERT INTO no_receipt_returns (
                return_id,
                customer_mobile,
                sku_id,
                qty_returned,
                refund_amount,
                business_date,
                till_id,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                return_item.return_id,
                return_item.customer_mobile,
                return_item.sku_id,
                return_item.qty_returned,
                return_item.refund_amount,
                return_item.business_date.isoformat(),
                return_item.till_id,
                return_item.created_at.isoformat(),
            ),
        )
