
import json
import sqlite3
import uuid
from pathlib import Path
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from pos import config

from pos.domain.models import (
    Transaction,
    TransactionLine,
    Tender,
    ApprovalLog,
)

from pos.domain.sales import create_sale
from pos.domain.totals import calculate_transaction_totals
from pos.domain.discounts import validate_discount
from pos.domain.returns import (
    create_return,
    create_no_receipt_return,
)
from pos.domain.voids import void_transaction
from pos.domain.money import format_money

from pos.till.offline_queue import OfflineQueue
from pos.sync.synchronization import synchronise_transactions
from pos.reports.reconciliation import reconcile_till


BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "pos_cli.db"


# -----------------------------------------
# DATABASE
# -----------------------------------------

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    return conn


def initialise_database():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                txn_id TEXT PRIMARY KEY,
                transaction_data TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS returns (
                return_id TEXT PRIMARY KEY,
                original_txn_id TEXT,
                return_data TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS no_receipt_returns (
                return_id TEXT PRIMARY KEY,
                mobile TEXT NOT NULL,
                amount INTEGER NOT NULL,
                business_date TEXT NOT NULL,
                return_data TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS approvals (
                approval_id TEXT PRIMARY KEY,
                txn_id TEXT NOT NULL,
                approval_data TEXT NOT NULL
            )
        """)

        # Demo product catalogue. Prices are stored in paise.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS products (
                sku_id TEXT PRIMARY KEY,
                product_name TEXT NOT NULL,
                unit_price INTEGER NOT NULL,
                tax_rate REAL NOT NULL,
                active INTEGER NOT NULL DEFAULT 1
            )
        """)

        sample_products = [
            ("SKU-001", "Rice", 6000, 5.0),
            ("SKU-002", "Sugar", 4500, 5.0),
            ("SKU-003", "Milk", 3000, 5.0),
            ("SKU-004", "Bread", 4000, 5.0),
            ("SKU-005", "Oil", 15000, 5.0),
        ]

        conn.executemany("""
            INSERT OR IGNORE INTO products
            (sku_id, product_name, unit_price, tax_rate)
            VALUES (?, ?, ?, ?)
        """, sample_products)


# -----------------------------------------
# COMMON HELPERS
# -----------------------------------------

def money_to_paise(value):

    try:
        amount = Decimal(value.strip())

    except (InvalidOperation, AttributeError):
        raise ValueError("Enter a valid amount.")

    if not amount.is_finite():
        raise ValueError("Invalid money amount.")

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if amount.as_tuple().exponent < -2:
        raise ValueError("Maximum two decimal places allowed.")

    return int(amount * 100)


def ask_integer(message, minimum=1):

    while True:

        try:
            value = int(input(message))

            if value < minimum:
                raise ValueError

            return value

        except ValueError:
            print(f"Enter a valid whole number (minimum {minimum}).")


def ask_money(message):
    return money_to_paise(input(message))


def ask_date():

    value = input("Business date (YYYY-MM-DD, Enter for today): ").strip()

    if not value:
        return date.today()

    return date.fromisoformat(value)


def to_json(value):

    return json.dumps(value, default=str)


def get_product(sku_id):
    """Return one active product from the local catalogue."""
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT sku_id, product_name, unit_price, tax_rate
            FROM products
            WHERE UPPER(sku_id) = UPPER(?) AND active = 1
            """,
            (sku_id.strip(),)
        ).fetchone()

    if row is None:
        return None

    return dict(row)


def show_product_catalogue():
    """Display the sample products available for checkout."""
    with get_connection() as conn:
        products = conn.execute(
            """
            SELECT sku_id, product_name, unit_price, tax_rate
            FROM products
            WHERE active = 1
            ORDER BY sku_id
            """
        ).fetchall()

    print("\n--- PRODUCT CATALOGUE (DEMO DATA) ---")
    print(f"{'SKU':<12} {'Product':<15} {'Price':>12} {'GST':>7}")
    print("-" * 50)

    for product in products:
        print(
            f"{product['sku_id']:<12} "
            f"{product['product_name']:<15} "
            f"₹{format_money(product['unit_price']):>10} "
            f"{product['tax_rate']:>5.1f}%"
        )

    # print("\nNote: These are sample products and prices for demonstration.")


def save_transaction(transaction):

    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO transactions
            (txn_id, transaction_data)
            VALUES (?, ?)
            """,
            (
                transaction["txn_id"],
                to_json(transaction)
            )
        )


def get_transaction(txn_id):

    with get_connection() as conn:

        row = conn.execute(
            """
            SELECT transaction_data
            FROM transactions
            WHERE txn_id = ?
            """,
            (txn_id,)
        ).fetchone()

    if row is None:
        raise ValueError("Transaction not found.")

    return json.loads(row["transaction_data"])


def get_all_transactions():

    with get_connection() as conn:

        rows = conn.execute(
            "SELECT transaction_data FROM transactions"
        ).fetchall()

    return [
        json.loads(row["transaction_data"])
        for row in rows
    ]


def save_approval(approval):

    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO approvals
            VALUES (?, ?, ?)
            """,
            (
                approval.id,
                approval.txn_id,
                to_json(approval.__dict__)
            )
        )


# -----------------------------------------
# 1. CREATE SALE
# -----------------------------------------

def create_sale_flow():

    print("\n--- CREATE NEW SALE ---")
    show_product_catalogue()

    txn_id = "TXN-" + uuid.uuid4().hex[:10].upper()
    lines = []

    # Add products by SKU. Price and GST come from the local catalogue.
    while True:
        sku = input("\nEnter product SKU (Enter to finish): ").strip().upper()

        if not sku:
            break

        product = get_product(sku)

        if product is None:
            print("Product not found. Please choose a SKU from the catalogue.")
            continue

        qty = ask_integer("Quantity: ")
        discount_text = input(
            "Discount percentage (0 if none): "
        ).strip() or "0"

        try:
            discount = Decimal(discount_text)
        except InvalidOperation:
            print("Enter a valid discount percentage.")
            continue

        if not discount.is_finite() or not 0 <= discount <= 100:
            print("Discount must be between 0 and 100.")
            continue

        line = TransactionLine(
            txn_id=txn_id,
            line_no=len(lines) + 1,
            sku_id=product["sku_id"],
            qty=qty,
            unit_price=product["unit_price"],
            line_discount_pct=float(discount),
            tax_rate=float(product["tax_rate"]),
            line_total=0
        )

        lines.append(line)
        print(
            f"Added: {product['product_name']} x {qty} "
            f"| Unit price: ₹{format_money(product['unit_price'])}"
        )

    if not lines:
        print("Sale cancelled.")
        return

    # Apply the configured discount policy.
    gross = sum(line.qty * line.unit_price for line in lines)
    discount_total = sum(
        round(
            line.qty * line.unit_price
            * line.line_discount_pct / 100
        )
        for line in lines
    )

    approval_needed = (
        any(line.line_discount_pct > 10 for line in lines)
        or discount_total > gross * 0.15
    )

    manager_id = None
    reason = None

    if approval_needed:
        print("\nManager approval required.")
        manager_id = input("Manager ID: ").strip()
        reason = input(
            "Reason (price_match/damaged/loyalty_goodwill/other): "
        ).strip()

        validate_discount(
            lines,
            manager_id=manager_id,
            reason_code=reason,
            manager_approved=True
        )
    else:
        validate_discount(lines)

    # Calculate line totals for storage and calculate the final bill.
    for line in lines:
        gross_line = line.qty * line.unit_price
        discount_line = round(
            gross_line * line.line_discount_pct / 100
        )
        line.line_total = gross_line - discount_line

    bill = calculate_transaction_totals(lines)

    print("\n========== BILL SUMMARY ==========")
    for line in lines:
        product = get_product(line.sku_id)
        print(
            f"{product['product_name']} ({line.sku_id}) "
            f"x {line.qty} = ₹{format_money(line.line_total)}"
        )

    print("----------------------------------")
    print("Subtotal:    ₹", format_money(bill["subtotal"]))
    print("Discount:    ₹", format_money(bill["discount_total"]))
    print("Tax:         ₹", format_money(bill["tax_total"]))
    print("Amount due:  ₹", format_money(bill["grand_total"]))
    print("----------------------------------")

    # Collect one or more payment methods until the amount due is covered.
    tenders = []
    sequence = 1
    paid_total = 0

    print("\nAvailable payments: cash, card, upi, gift_card")

    while paid_total < bill["grand_total"]:
        remaining = bill["grand_total"] - paid_total
        print("Remaining amount: ₹", format_money(remaining))

        method = input("Payment method: ").strip().lower()
        if method not in {"cash", "card", "upi", "gift_card"}:
            print("Invalid payment method.")
            continue

        amount = ask_money("Payment amount (INR): ")
        reference = None
        gateway_token = None

        if method == "card":
            gateway_token = input(
                "Gateway token (never enter card details): "
            ).strip()
            if not gateway_token:
                print("Gateway token is required for card payment.")
                continue
        elif method in {"upi", "gift_card"}:
            reference = input("Payment reference: ").strip()
            if not reference:
                print("Payment reference is required.")
                continue

        tenders.append(
            Tender(
                txn_id=txn_id,
                seq=sequence,
                method=method,
                amount=amount,
                reference=reference,
                gateway_token=gateway_token
            )
        )

        sequence += 1
        paid_total += amount

        if paid_total < bill["grand_total"]:
            print("Payment is not complete. Please add another payment method.")

    # Existing sale business logic validates the tender details.
    sale = create_sale(
        txn_id=txn_id,
        lines=lines,
        tenders=tenders
    )

    transaction = {
        "txn_id": txn_id,
        "store_id": config.STORE_ID,
        "till_id": config.TILL_ID,
        "cashier_id": input("Cashier ID: ").strip() or "C001",
        "business_date": date.today().isoformat(),
        "status": sale["status"],
        "subtotal": sale["subtotal"],
        "discount_total": sale["discount_total"],
        "tax_total": sale["tax_total"],
        "grand_total": sale["grand_total"],
        "change": sale["change"],
        "offline": True,
        "lines": [line.__dict__ for line in lines],
        "tenders": [tender.__dict__ for tender in tenders]
    }

    save_transaction(transaction)

    if approval_needed:
        approval = ApprovalLog(
            id="DISC-" + txn_id,
            txn_id=txn_id,
            action="discount_override",
            manager_id=manager_id,
            reason_code=reason
        )
        save_approval(approval)

    queue = OfflineQueue()
    queue_status = queue.add_transaction(transaction)

    print("\n========== SALE RECEIPT ==========")
    print("Transaction ID:", txn_id)
    print("Subtotal: ₹", format_money(sale["subtotal"]))
    print("Discount: ₹", format_money(sale["discount_total"]))
    print("Tax: ₹", format_money(sale["tax_total"]))
    print("Grand total: ₹", format_money(sale["grand_total"]))
    print("Amount paid: ₹", format_money(paid_total))
    print("Change: ₹", format_money(sale["change"]))
    print("Offline queue:", queue_status)
    print("Sale completed successfully.")


# -----------------------------------------
# 2. VIEW TRANSACTIONS
# -----------------------------------------

def view_transactions():

    transactions = get_all_transactions()

    if not transactions:
        print("No transactions available.")
        return

    print("\n--- TRANSACTION HISTORY ---")

    for txn in transactions:

        print(
            txn["txn_id"],
            "|",
            txn["business_date"],
            "|",
            txn["status"],
            "| ₹",
            format_money(txn["grand_total"])
        )


# -----------------------------------------
# 3. RETURN WITH RECEIPT
# -----------------------------------------

def process_return():

    txn_id = input("Original transaction ID: ").strip()

    original = get_transaction(txn_id)

    original["business_date"] = date.fromisoformat(
        original["business_date"]
    )

    # Convert stored line dictionaries into objects
    original["lines"] = [
        TransactionLine(**line)
        for line in original["lines"]
    ]

    with get_connection() as conn:

        rows = conn.execute(
            """
            SELECT return_data
            FROM returns
            WHERE original_txn_id = ?
            """,
            (txn_id,)
        ).fetchall()

    previous_returns = []

    for row in rows:

        data = json.loads(row["return_data"])

        previous_returns.extend(data["lines"])

    print("\nOriginal sale items:")

    for line in original["lines"]:

        print(
            line.line_no,
            line.sku_id,
            "Quantity:",
            line.qty
        )

    return_lines = []

    while True:

        line_no = input(
            "Line number to return (Enter to finish): "
        ).strip()

        if not line_no:
            break

        return_lines.append({
            "line_no": int(line_no),
            "qty": ask_integer("Return quantity: ")
        })

    if not return_lines:
        print("Return cancelled.")
        return

    result = create_return(
        original,
        return_lines,
        previous_returns,
        date.today()
    )

    return_id = "RET-" + uuid.uuid4().hex[:10].upper()

    refund = 0

    for item in result["lines"]:

        line = next(
            line for line in original["lines"]
            if line.line_no == item["line_no"]
        )

        per_unit = line.line_total // line.qty

        refund_amount = per_unit * item["qty_returned"]

        item["refund_amount"] = refund_amount

        refund += refund_amount

    result["return_id"] = return_id
    result["refund_amount"] = refund
    result["created_at"] = datetime.now().isoformat()

    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO returns
            VALUES (?, ?, ?)
            """,
            (
                return_id,
                txn_id,
                to_json(result)
            )
        )

    print("\nReturn completed.")
    print("Return ID:", return_id)
    print("Refund: ₹", format_money(refund))


# -----------------------------------------
# 4. RETURN WITHOUT RECEIPT
# -----------------------------------------

def process_no_receipt_return():

    mobile = input("Customer mobile number: ").strip()

    amount = ask_money("Return amount (INR): ")

    today = date.today()

    with get_connection() as conn:

        rows = conn.execute(
            """
            SELECT mobile, amount, business_date
            FROM no_receipt_returns
            """
        ).fetchall()

    daily_returns = [
        {
            "mobile": row["mobile"],
            "amount": row["amount"],
            "date": date.fromisoformat(row["business_date"])
        }
        for row in rows
    ]

    manager_id = None
    approved = False

    if amount > 100000:

        print("Manager approval required for returns above ₹1,000.")

        manager_id = input("Manager ID: ").strip()

        if not manager_id:
            raise ValueError("Manager ID is required.")

        approved = True

    result = create_no_receipt_return(
        mobile,
        amount,
        today,
        daily_returns,
        manager_approved=approved
    )

    return_id = "NRET-" + uuid.uuid4().hex[:10].upper()

    result["return_id"] = return_id
    result["created_at"] = datetime.now().isoformat()

    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO no_receipt_returns
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                return_id,
                mobile,
                amount,
                today.isoformat(),
                to_json(result)
            )
        )

    if approved:

        approval = ApprovalLog(
            id="NRET-APP-" + return_id,
            txn_id=return_id,
            action="return_no_receipt",
            manager_id=manager_id,
            reason_code="other"
        )

        save_approval(approval)

    print("No-receipt return completed.")
    print("Return ID:", return_id)
    print("Refund: ₹", format_money(amount))


# -----------------------------------------
# 5. DISCOUNT POLICY
# -----------------------------------------

def show_discount_policy():

    print("""
    DISCOUNT POLICY

    Cashier line discount: Up to 10%

    Total discount: Up to 15%

    Above either limit:
    - Manager approval required
    - Manager ID required
    - Valid reason code required

    Valid reasons:
    price_match
    damaged
    loyalty_goodwill
    other
    """)


# -----------------------------------------
# 6. MANAGER APPROVAL INFORMATION
# -----------------------------------------

def view_approvals():

    with get_connection() as conn:

        rows = conn.execute(
            "SELECT approval_data FROM approvals"
        ).fetchall()

    if not rows:
        print("No manager approvals recorded.")
        return

    print("\n--- MANAGER APPROVAL HISTORY ---")

    for row in rows:

        approval = json.loads(row["approval_data"])

        print(
            approval["id"],
            "|",
            approval["action"],
            "| Manager:",
            approval["manager_id"],
            "| Reason:",
            approval["reason_code"]
        )


# -----------------------------------------
# 7. VOID TRANSACTION
# -----------------------------------------

def void_sale():

    txn_id = input("Transaction ID to void: ").strip()

    data = get_transaction(txn_id)

    transaction = Transaction(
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
        offline=data["offline"]
    )

    manager_id = input("Manager ID: ").strip()

    reason = input(
        "Reason (price_match/damaged/loyalty_goodwill/other): "
    ).strip()

    result = void_transaction(
        transaction,
        date.today(),
        manager_id,
        reason
    )

    data["status"] = result["status"]

    with get_connection() as conn:

        conn.execute(
            """
            UPDATE transactions
            SET transaction_data = ?
            WHERE txn_id = ?
            """,
            (to_json(data), txn_id)
        )

    save_approval(result["approval"])

    print("Transaction voided successfully.")


# -----------------------------------------
# 8. OFFLINE QUEUE
# -----------------------------------------

def view_offline_queue():

    queue = OfflineQueue()

    pending = queue.get_pending_transactions()

    print("\n--- OFFLINE QUEUE ---")

    print("Pending transactions:", len(pending))

    for item in pending:

        txn = item["transaction"]

        print(
            item["txn_id"],
            "| ₹",
            format_money(txn["grand_total"])
        )

 

# -----------------------------------------
# 9. SYNCHRONISATION
# -----------------------------------------

def synchronise_queue():

    queue = OfflineQueue()

    class QueueAdapter:

        def get_pending_batch(self, limit=500):
            return queue.get_batch(limit)

        def mark_as_synced(self, txn_id):
            return queue.mark_as_synced(txn_id)

    print("\n--- OFFLINE SYNCHRONISATION ---")
    print("Mode: Local simulation")

    result = synchronise_transactions(QueueAdapter())

    print("\n--- SYNC RESULT ---")
    print("Successfully synced:", result["synced"])
    print("Failed:", result["failed"])



# -----------------------------------------
# 10. END-OF-DAY RECONCILIATION
# -----------------------------------------

def end_of_day_reconciliation():

    till_id = input(
        "Till ID (Enter for configured till): "
    ).strip() or config.TILL_ID

    business_day = ask_date()

    transactions = get_all_transactions()

    with get_connection() as conn:

        rows = conn.execute(
            "SELECT return_data FROM returns"
        ).fetchall()

    refunds = []

    for row in rows:

        item = json.loads(row["return_data"])

        created_at = datetime.fromisoformat(
            item["created_at"]
        )

        refunds.append({
            "original_txn_id": item["original_txn_id"],
            "refund_amount": item["refund_amount"],
            "created_at": created_at
        })

    tenders = []

    for txn in transactions:

        tenders.extend(txn["tenders"])

    result = reconcile_till(
        transactions,
        refunds,
        tenders,
        till_id,
        business_day.isoformat()
    )

    print("\n--- END OF DAY REPORT ---")

    for key, value in result.items():

        if isinstance(value, int):
            print(key, ": ₹", format_money(value))
        else:
            print(key, ":", value)

    print("\nReconciliation status:", result["status"])


# -----------------------------------------
# MAIN MENU
# -----------------------------------------

import sys
def main():

    initialise_database()

    actions = {
        "1": create_sale_flow,
        "2": view_transactions,
        "3": process_return,
        "4": process_no_receipt_return,
        "5": show_discount_policy,
        "6": view_approvals,
        "7": void_sale,
        "8": view_offline_queue,
        "9": synchronise_queue,
        "10": end_of_day_reconciliation
    }

    while True:

        print("""
========================================
          RETAIL POS - TILL CLI
========================================

1.  Create New Sale
2.  View Transactions
3.  Process Return With Receipt
4.  Process Return Without Receipt
5.  View Discount Policy
6.  View Manager Approvals
7.  Void Transaction
8.  View Offline Queue
9.  Synchronise Transactions
10. End-of-Day Reconciliation

0.  Exit

========================================
""", flush=True)

        choice = input("Select an option: ").strip()

        if choice == "0":
            print("\nThank you for using Retail POS.", flush=True)
            break

        action = actions.get(choice)

        if action is None:
            print("\nInvalid option. Please select 0-10.", flush=True)
            continue

        print("\n" + "=" * 40, flush=True)

        try:
            action()

        except (ValueError, KeyError, TypeError, sqlite3.Error) as error:
            print(f"\nOperation failed: {error}", flush=True)

        except Exception as error:
            print(f"\nUnexpected error: {error}", flush=True)

        finally:
            sys.stdout.flush()
            print("\n" + "=" * 40, flush=True)


if __name__ == "__main__":
    main()
