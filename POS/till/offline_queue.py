
import sqlite3
import json
from pathlib import Path
from datetime import datetime


# SQLite database location
BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "data" / "offline_queue.db"


class OfflineQueue:

    def __init__(self, db_path=DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.create_table()

    def create_table(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS offline_transactions (
                    txn_id TEXT PRIMARY KEY,
                    transaction_data TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TEXT NOT NULL,
                    synced_at TEXT
                )
            """)

    def add_transaction(self, transaction):

        if transaction.get("status") != "completed":
            raise ValueError("Only completed transactions can be queued")

        txn_id = transaction.get("txn_id")

        if not txn_id:
            raise ValueError("Transaction ID is required")

        transaction_json = json.dumps(transaction, default=str)

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                INSERT OR IGNORE INTO offline_transactions
                (txn_id, transaction_data, status, created_at)
                VALUES (?, ?, 'pending', ?)
            """, (
                txn_id,
                transaction_json,
                datetime.now().isoformat()
            ))

            if cursor.rowcount == 0:
                return "already_queued"

        return "queued"

    def get_pending_transactions(self):

        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute("""
                SELECT txn_id, transaction_data
                FROM offline_transactions
                WHERE status = 'pending'
            """).fetchall()

        return [
            {
                "txn_id": row[0],
                "transaction": json.loads(row[1])
            }
            for row in rows
        ]

    

    def mark_as_synced(self, txn_id):

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                UPDATE offline_transactions
                SET status = 'synced', synced_at = ?
                WHERE txn_id = ? AND status = 'pending'
            """, (datetime.now().isoformat(), txn_id))

        return cursor.rowcount == 1

    
    def get_pending_batch(self, limit=500):

        if limit < 1 or limit > 500:
            raise ValueError("Batch size must be between 1 and 500")

        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute("""
                SELECT txn_id, transaction_data
                FROM offline_transactions
                WHERE status = 'pending'
                ORDER BY created_at, txn_id
                LIMIT ?
            """, (limit,)).fetchall()

        return [
            {
                "txn_id": row[0],
                "transaction": json.loads(row[1])
            }
            for row in rows
        ]


