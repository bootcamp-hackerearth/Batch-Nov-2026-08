import json
import sqlite3

from pathlib import Path
from datetime import date, datetime, timezone, timedelta
from decimal import Decimal

from pos.config import OFFLINE_MAX_TXNS, OFFLINE_MAX_HOURS
from pos.domain.models import (
    Transaction,
    TransactionLine,
    Tender,
    ReturnLine,
    NoReceiptReturn,
)


DEFAULT_DB_PATH = Path(__file__).resolve().parent / "offline_queue.db"


# ---------------------------------------------------------
# SERIALIZATION HELPERS
# ---------------------------------------------------------

def _transaction_to_dict(transaction: Transaction) -> dict:
    """Convert a Transaction object into JSON-compatible data."""

    return {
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
        "offline": transaction.offline,
        "synced_at": (
            transaction.synced_at.isoformat()
            if transaction.synced_at else None
        ),
        "change_given": transaction.change_given,
    }


def _line_to_dict(line: TransactionLine) -> dict:
    """Convert a TransactionLine object into JSON-compatible data."""

    return {
        "txn_id": line.txn_id,
        "line_no": line.line_no,
        "sku_id": line.sku_id,
        "qty": line.qty,
        "unit_price": line.unit_price,
        "line_discount_pct": str(line.line_discount_pct),
        "tax_rate": str(line.tax_rate),
        "line_total": line.line_total,
        "discount_reason": line.discount_reason,
    }


def _tender_to_dict(tender: Tender) -> dict:
    """Convert a Tender object into JSON-compatible data."""

    return {
        "txn_id": tender.txn_id,
        "seq": tender.seq,
        "method": tender.method,
        "amount": tender.amount,
        "reference": tender.reference,
    }


def _dict_to_transaction(data: dict) -> Transaction:
    """Convert stored transaction data into a Transaction object."""

    return Transaction(
        txn_id=data["txn_id"],
        store_id=data["store_id"],
        till_id=data["till_id"],
        cashier_id=data["cashier_id"],
        business_date=date.fromisoformat(data["business_date"]),
        status=data["status"],
        subtotal=data["subtotal"],
        discount_total=data["discount_total"],
        tax_total=data["tax_total"],
        grand_total=data["grand_total"],
        offline=data["offline"],
        synced_at=(
            datetime.fromisoformat(data["synced_at"])
            if data.get("synced_at") else None
        ),
        change_given=data.get("change_given", 0),
    )


def _dict_to_line(data: dict) -> TransactionLine:
    """Convert stored line data into a TransactionLine object."""

    return TransactionLine(
        txn_id=data["txn_id"],
        line_no=data["line_no"],
        sku_id=data["sku_id"],
        qty=data["qty"],
        unit_price=data["unit_price"],
        line_discount_pct=Decimal(data["line_discount_pct"]),
        tax_rate=Decimal(data["tax_rate"]),
        line_total=data["line_total"],
        discount_reason=data.get("discount_reason"),
    )


def _dict_to_tender(data: dict) -> Tender:
    """Convert stored tender data into a Tender object."""

    return Tender(
        txn_id=data["txn_id"],
        seq=data["seq"],
        method=data["method"],
        amount=data["amount"],
        reference=data.get("reference"),
    )


# ---------------------------------------------------------
# DATABASE TABLE CREATION
# ---------------------------------------------------------

def create_offline_queue(db_path=DEFAULT_DB_PATH):
    """
    Create all POS storage tables.

    pos_transactions:
        Permanent storage for completed sales.

    offline_transactions:
        Queue for offline transactions waiting for synchronization.

    receipt_returns:
        Permanent storage for receipt-based returns.

    no_receipt_returns:
        Permanent storage for no-receipt returns.
    """

    with sqlite3.connect(db_path) as connection:

        # Permanent transaction history.
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS pos_transactions (
                txn_id TEXT PRIMARY KEY,
                transaction_data TEXT NOT NULL,
                lines_data TEXT NOT NULL,
                tenders_data TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        # Offline synchronization queue.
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

        # Offline session tracking.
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

        # Receipt-based return history.
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS receipt_returns (
                return_id TEXT PRIMARY KEY,
                original_txn_id TEXT NOT NULL,
                line_no INTEGER NOT NULL,
                qty_returned INTEGER NOT NULL,
                refund_amount INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )

        # No-receipt return history.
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

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_receipt_returns_original
            ON receipt_returns (original_txn_id, line_no)
            """
        )

        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_no_receipt_mobile_date
            ON no_receipt_returns (customer_mobile, business_date)
            """
        )


# ---------------------------------------------------------
# PERMANENT TRANSACTION STORAGE
# ---------------------------------------------------------

def store_completed_transaction(
    transaction: Transaction,
    lines: list[TransactionLine],
    tenders: list[Tender],
    db_path=DEFAULT_DB_PATH,
    now=None,
):
    """
    Store every completed sale permanently.

    Call this for both online and offline sales.
    This function does not enforce offline session limits.
    """

    if not lines:
        raise ValueError("Transaction must contain at least one line.")

    if not tenders:
        raise ValueError("Transaction must contain at least one tender.")

    if any(line.txn_id != transaction.txn_id for line in lines):
        raise ValueError("Transaction line ID does not match.")

    if any(tender.txn_id != transaction.txn_id for tender in tenders):
        raise ValueError("Tender transaction ID does not match.")

    current_time = now or datetime.now(timezone.utc)

    transaction_data = _transaction_to_dict(transaction)
    lines_data = [_line_to_dict(line) for line in lines]
    tenders_data = [_tender_to_dict(tender) for tender in tenders]

    create_offline_queue(db_path)

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            INSERT INTO pos_transactions (
                txn_id,
                transaction_data,
                lines_data,
                tenders_data,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                transaction.txn_id,
                json.dumps(transaction_data),
                json.dumps(lines_data),
                json.dumps(tenders_data),
                current_time.isoformat(),
            ),
        )


def update_stored_transaction(
    transaction: Transaction,
    db_path=DEFAULT_DB_PATH,
):
    """
    Update an existing transaction in permanent SQLite storage.

    Used when a completed transaction is voided.
    """
    create_offline_queue(db_path)

    transaction_data = _transaction_to_dict(transaction)

    with sqlite3.connect(db_path) as connection:
        cursor = connection.execute(
            """
            UPDATE pos_transactions
            SET transaction_data = ?
            WHERE txn_id = ?
            """,
            (
                json.dumps(transaction_data),
                transaction.txn_id,
            ),
        )

        if cursor.rowcount == 0:
            raise ValueError(
                "Transaction not found in permanent storage."
            )



def get_completed_transaction(
    txn_id: str,
    db_path=DEFAULT_DB_PATH,
):
    """
    Retrieve a transaction and its lines and tenders.

    Returns:
        None if the transaction does not exist.

        Otherwise returns:
        {
            "transaction": Transaction,
            "lines": list[TransactionLine],
            "tenders": list[Tender]
        }
    """

    create_offline_queue(db_path)

    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row

        row = connection.execute(
            """
            SELECT *
            FROM pos_transactions
            WHERE txn_id = ?
            """,
            (txn_id,),
        ).fetchone()

    if row is None:
        return None

    transaction_data = json.loads(row["transaction_data"])
    lines_data = json.loads(row["lines_data"])
    tenders_data = json.loads(row["tenders_data"])

    return {
        "transaction": _dict_to_transaction(transaction_data),
        "lines": [_dict_to_line(item) for item in lines_data],
        "tenders": [_dict_to_tender(item) for item in tenders_data],
    }


# ---------------------------------------------------------
# RECEIPT-BASED RETURN STORAGE
# ---------------------------------------------------------

def store_receipt_return(
    return_item: ReturnLine,
    db_path=DEFAULT_DB_PATH,
):
    """Store a validated receipt-based return in SQLite."""

    if return_item.qty_returned <= 0:
        raise ValueError("Returned quantity must be positive.")

    if return_item.refund_amount < 0:
        raise ValueError("Refund amount cannot be negative.")

    create_offline_queue(db_path)

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            INSERT INTO receipt_returns (
                return_id,
                original_txn_id,
                line_no,
                qty_returned,
                refund_amount,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                return_item.return_id,
                return_item.original_txn_id,
                return_item.line_no,
                return_item.qty_returned,
                return_item.refund_amount,
                return_item.created_at.isoformat(),
            ),
        )


def get_receipt_returns(
    original_txn_id: str,
    line_no: int | None = None,
    db_path=DEFAULT_DB_PATH,
) -> list[ReturnLine]:
    """
    Retrieve receipt-based returns for a transaction.

    If line_no is provided, retrieve returns for that line only.
    """

    create_offline_queue(db_path)

    with sqlite3.connect(db_path) as connection:
        connection.row_factory = sqlite3.Row

        if line_no is None:
            rows = connection.execute(
                """
                SELECT *
                FROM receipt_returns
                WHERE original_txn_id = ?
                ORDER BY created_at
                """,
                (original_txn_id,),
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT *
                FROM receipt_returns
                WHERE original_txn_id = ?
                  AND line_no = ?
                ORDER BY created_at
                """,
                (original_txn_id, line_no),
            ).fetchall()

    return [
        ReturnLine(
            return_id=row["return_id"],
            original_txn_id=row["original_txn_id"],
            line_no=row["line_no"],
            qty_returned=row["qty_returned"],
            refund_amount=row["refund_amount"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )
        for row in rows
    ]


def get_total_returned_quantity(
    original_txn_id: str,
    line_no: int,
    db_path=DEFAULT_DB_PATH,
) -> int:
    """Return the total quantity already returned for a transaction line."""

    create_offline_queue(db_path)

    with sqlite3.connect(db_path) as connection:
        row = connection.execute(
            """
            SELECT COALESCE(SUM(qty_returned), 0)
            FROM receipt_returns
            WHERE original_txn_id = ?
              AND line_no = ?
            """,
            (original_txn_id, line_no),
        ).fetchone()

    return row[0]


# ---------------------------------------------------------
# OFFLINE SESSION MANAGEMENT
# ---------------------------------------------------------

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
def is_offline_session_expired(db_path=DEFAULT_DB_PATH, now=None):
    """Check whether the active offline session reached its time limit."""

    session = get_offline_session(db_path)

    if not session or not session["active"]:
        return False

    started_at = datetime.fromisoformat(session["started_at"])

    if started_at.tzinfo is None:
        started_at = started_at.replace(tzinfo=timezone.utc)

    current_time = now or datetime.now(timezone.utc)

    if current_time.tzinfo is None:
        current_time = current_time.replace(tzinfo=timezone.utc)

    elapsed = current_time - started_at

    return elapsed >= timedelta(hours=OFFLINE_MAX_HOURS)

# ---------------------------------------------------------
# OFFLINE TRANSACTION QUEUE
# ---------------------------------------------------------

def store_offline_transaction(
    transaction: Transaction,
    lines: list[TransactionLine],
    tenders: list[Tender],
    db_path=DEFAULT_DB_PATH,
    now=None,
):
    """Store an offline transaction while enforcing session limits."""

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

    transaction_data = _transaction_to_dict(transaction)
    transaction_data["offline"] = True

    lines_data = [_line_to_dict(line) for line in lines]
    tenders_data = [_tender_to_dict(tender) for tender in tenders]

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
            if any(
                tender.method.strip().lower() != "cash"
                for tender in tenders
            ):
                raise ValueError(
                    "After the offline time limit, only cash payments are allowed."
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

    create_offline_queue(db_path)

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

    create_offline_queue(db_path)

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


# ---------------------------------------------------------
# NO-RECEIPT RETURN STORAGE
# ---------------------------------------------------------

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

    if return_item.business_date is None:
        raise ValueError("Business date is required for a no-receipt return.")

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