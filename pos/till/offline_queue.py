
import sqlite3
from datetime import datetime, timedelta
from typing import Optional
from contextlib import closing
from pathlib import Path


from pos.config import OFFLINE_MAX_TXNS, OFFLINE_MAX_HOURS
from pos.domain.models import Transaction


DB_PATH = Path(__file__).resolve().parents[2] / "offline.db"

def create_database():
    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS offline_transactions (
            txn_id TEXT PRIMARY KEY,
            store_id TEXT,
            till_id TEXT,
            cashier_id TEXT,
            business_date TEXT,
            status TEXT,
            subtotal INTEGER,
            discount_total INTEGER,
            tax_total INTEGER,
            grand_total INTEGER,
            offline INTEGER
        )
    """)

    connection.commit()
    connection.close()


create_database()


def save_transaction(txn: Transaction) -> None:

    with closing(sqlite3.connect(DB_PATH)) as connection:

        try:
            with connection:
                cursor = connection.cursor()

                cursor.execute("""
                    INSERT INTO offline_transactions
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    txn.txn_id,
                    txn.store_id,
                    txn.till_id,
                    txn.cashier_id,
                    str(txn.business_date),
                    txn.status,
                    txn.subtotal,
                    txn.discount_total,
                    txn.tax_total,
                    txn.grand_total,
                    1 if txn.offline else 0
                ))

            print("Transaction saved in offline queue")

        except sqlite3.IntegrityError:
            print("Transaction already exists")



def get_transactions():

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM offline_transactions")

    records = cursor.fetchall()

    connection.close()

    return records

def get_pending_transactions():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM offline_transactions
        WHERE offline = 1
    """)

    records = cursor.fetchall()
    connection.close()

    transactions = []

    for record in records:
        txn = {
            "txn_id": record[0],
            "store_id": record[1],
            "till_id": record[2],
            "cashier_id": record[3],
            "business_date": record[4],
            "status": record[5],
            "subtotal": record[6],
            "discount_total": record[7],
            "tax_total": record[8],
            "grand_total": record[9],
            "offline": bool(record[10])
        }

        transactions.append(txn)

    return transactions

def mark_as_synced(txn_id):

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE offline_transactions
        SET offline = 0
        WHERE txn_id = ?
    """, (txn_id,))

    connection.commit()
    connection.close()

    print("Transaction marked as synced")

def check_offline_limit(
    transaction_count: int,
    offline_started_at: datetime,
    current_time: Optional[datetime] = None
) -> bool:

    if current_time is None:
        current_time = datetime.now()

    if transaction_count >= OFFLINE_MAX_TXNS:
        raise ValueError("Offline transaction limit reached")

    elapsed_time = current_time - offline_started_at

    if elapsed_time < timedelta(0):
        raise ValueError("Invalid offline start time")

    if elapsed_time >= timedelta(hours=OFFLINE_MAX_HOURS):
        raise ValueError("Offline time limit reached")

    return True

# mark_as_synced("T101")

# print("Pending transactions:", get_pending_transactions())

# test_txn = Transaction(
#     "T101",
#     "STORE01",
#     "TILL01",
#     "CASHIER01",
#     date.today(),
#     "completed",
#     10000,
#     0,
#     500,
#     10500,
#     True
# )



