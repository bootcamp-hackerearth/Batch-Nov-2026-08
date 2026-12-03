import sqlite3


def create_database():
    connection = sqlite3.connect("offline.db")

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

def save_transaction(txn):

    connection = sqlite3.connect("offline.db")
    cursor = connection.cursor()

    try:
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

        connection.commit()
        print("Transaction saved in offline queue")

    except sqlite3.IntegrityError:
        print("Transaction already exists")

    connection.close()

from datetime import date
from pos.domain.models import Transaction

def get_transactions():

    connection = sqlite3.connect("offline.db")

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM offline_transactions")

    records = cursor.fetchall()

    connection.close()

    return records

def get_pending_transactions():

    connection = sqlite3.connect("offline.db")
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

    connection = sqlite3.connect("offline.db")

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE offline_transactions
        SET offline = 0
        WHERE txn_id = ?
    """, (txn_id,))

    connection.commit()
    connection.close()

    print("Transaction marked as synced")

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



