
# import sqlite3
# import json
# from pathlib import Path
# from datetime import datetime


# # SQLite database location
# BASE_DIR = Path(__file__).resolve().parents[1]
# DB_PATH = BASE_DIR / "data" / "offline_queue.db"




# class OfflineQueue:

#     def __init__(self, db_path=DB_PATH):
#         self.db_path = Path(db_path)
#         self.db_path.parent.mkdir(parents=True, exist_ok=True)
#         self.create_table()

#     def create_table(self):
#         with sqlite3.connect(self.db_path) as conn:
#             conn.execute("""
#                 CREATE TABLE IF NOT EXISTS offline_transactions (
#                     txn_id TEXT PRIMARY KEY,
#                     transaction_data TEXT NOT NULL,
#                     status TEXT NOT NULL DEFAULT 'pending',
#                     created_at TEXT NOT NULL,
#                     synced_at TEXT
#                 )
#             """)

    

   


    

#     def get_pending_transactions(self):

#         with sqlite3.connect(self.db_path) as conn:
#             rows = conn.execute("""
#                 SELECT txn_id, transaction_data
#                 FROM offline_transactions
#                 WHERE status = 'pending'
#             """).fetchall()

#         return [
#             {
#                 "txn_id": row[0],
#                 "transaction": json.loads(row[1])
#             }
#             for row in rows
#         ]

    

#     def mark_as_synced(self, txn_id):

#         with sqlite3.connect(self.db_path) as conn:
#             cursor = conn.execute("""
#                 UPDATE offline_transactions
#                 SET status = 'synced', synced_at = ?
#                 WHERE txn_id = ? AND status = 'pending'
#             """, (datetime.now().isoformat(), txn_id))

#         return cursor.rowcount == 1

    
#     def get_pending_batch(self, limit=500):

#         if limit < 1 or limit > 500:
#             raise ValueError("Batch size must be between 1 and 500")

#         with sqlite3.connect(self.db_path) as conn:
#             rows = conn.execute("""
#                 SELECT txn_id, transaction_data
#                 FROM offline_transactions
#                 WHERE status = 'pending'
#                 ORDER BY created_at, txn_id
#                 LIMIT ?
#             """, (limit,)).fetchall()

#         return [
#             {
#                 "txn_id": row[0],
#                 "transaction": json.loads(row[1])
#             }
#             for row in rows
#         ]



import sqlite3
import json
from pathlib import Path
from datetime import datetime, timedelta


# Offline limits
MAX_OFFLINE_TRANSACTIONS = 5000
MAX_OFFLINE_HOURS = 4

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

    # Check R-05 offline limits
    def _check_offline_limits(self):

        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute("""
                SELECT COUNT(*), MIN(created_at)
                FROM offline_transactions
                WHERE status = 'pending'
            """).fetchone()

        pending_count, oldest_created_at = row

        # Check transaction count limit
        if pending_count >= MAX_OFFLINE_TRANSACTIONS:
            raise ValueError(
                "Offline transaction limit of 5000 reached"
            )

        # Check 4-hour limit
        if oldest_created_at:
            offline_start = datetime.fromisoformat(oldest_created_at)
            elapsed = datetime.now() - offline_start

            if elapsed >= timedelta(hours=MAX_OFFLINE_HOURS):
                raise ValueError(
                    "Offline time limit of 4 hours exceeded"
                )

    # Add completed transaction to offline queue
    def add_transaction(self, transaction):

        if transaction.get("status") != "completed":
            raise ValueError(
                "Only completed transactions can be queued"
            )

        txn_id = transaction.get("txn_id")

        if not txn_id:
            raise ValueError("Transaction ID is required")

        # Check duplicate transaction
        with sqlite3.connect(self.db_path) as conn:
            existing = conn.execute("""
                SELECT 1
                FROM offline_transactions
                WHERE txn_id = ?
            """, (txn_id,)).fetchone()

        if existing:
            return "already_queued"

        # Enforce offline limits
        self._check_offline_limits()

        transaction_json = json.dumps(
            transaction,
            default=str
        )

        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO offline_transactions
                (txn_id, transaction_data, status, created_at)
                VALUES (?, ?, 'pending', ?)
            """, (
                txn_id,
                transaction_json,
                datetime.now().isoformat()
            ))

        return "queued"

    # Get all pending transactions
    def get_pending_transactions(self):

        with sqlite3.connect(self.db_path) as conn:
            rows = conn.execute("""
                SELECT txn_id, transaction_data
                FROM offline_transactions
                WHERE status = 'pending'
                ORDER BY created_at
            """).fetchall()

        return [
            {
                "txn_id": row[0],
                "transaction": json.loads(row[1])
            }
            for row in rows
        ]

    # Get pending transactions in batches
    def get_batch(self, limit=500):

        if not isinstance(limit, int) or isinstance(limit, bool):
            raise ValueError("Batch limit must be an integer")

        if limit < 1 or limit > 500:
            raise ValueError("Batch limit must be between 1 and 500")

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

    # Mark transaction as synced
    def mark_as_synced(self, txn_id):

        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                UPDATE offline_transactions
                SET status = 'synced', synced_at = ?
                WHERE txn_id = ? AND status = 'pending'
            """, (
                datetime.now().isoformat(),
                txn_id
            ))

        return cursor.rowcount == 1

    # Remove successfully synced transactions
    def remove_synced(self, txn_ids):

        if not txn_ids:
            return 0

        with sqlite3.connect(self.db_path) as conn:
            placeholders = ",".join("?" for _ in txn_ids)

            cursor = conn.execute(
                f"""
                DELETE FROM offline_transactions
                WHERE txn_id IN ({placeholders})
                AND status = 'pending'
                """,
                tuple(txn_ids)
            )

        return cursor.rowcount
