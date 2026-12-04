import sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation
from uuid import uuid4
from pos.config import STORE_ID, TILL_ID
from pos.domain.models import Transaction, TransactionLine, Tender
from pos.domain.totals import calculate_transaction_totals
from pos.domain.tenders import validate_tenders
from pos.domain.returns import (
    validate_return_window,
    validate_return_receipt,
    create_return_line,
    create_no_receipt_return,
    validate_no_receipt_return_limits,
)
from pos.domain.voids import void_transaction
from pos.till.product_loader import load_products
from pos.sync.offline_queue import (
    create_offline_queue,
    store_offline_transaction,
    get_pending_transactions,
    get_customer_no_receipt_returns,
    store_no_receipt_return,
    DEFAULT_DB_PATH,
)
from pos.sync.sync_service import synchronize_pending_transactions
from pos.reports.reconciliation import reconcile_end_of_day


# Demonstration credentials only. Replace with secure manager authentication
# when the authentication module is implemented.
DEMO_MANAGER_ID = "M001"
DEMO_MANAGER_PIN = "1234"


def money(amount):
    """Convert paise into a rupee display string."""
    return f"₹{amount / 100:.2f}"


def get_integer(prompt, minimum=1):
    """Read a valid whole number."""
    while True:
        try:
            value = int(input(prompt))
            if value < minimum:
                print(f"Enter a number greater than or equal to {minimum}.")
                continue
            return value
        except ValueError:
            print("Please enter a valid whole number.")


def get_manager_approval():
    """Collect and verify demo manager credentials."""
    manager_id = input("Manager ID: ").strip()
    manager_pin = input("Manager PIN: ").strip()

    if manager_id == DEMO_MANAGER_ID and manager_pin == DEMO_MANAGER_PIN:
        return manager_id

    print("Manager approval failed.")
    return None


def display_products():
    """Display the available product catalogue."""
    products = load_products()

    print("\n========== PRODUCT CATALOGUE ==========")
    print(f"{'SKU':<12}{'Product':<16}{'Price':<14}{'Stock':<10}")
    print("-" * 52)

    for product in products.values():
        print(
            f"{product['sku_id']:<12}"
            f"{product['product_name']:<16}"
            f"{money(product['price']):<14}"
            f"{product['stock_quantity']:<10}"
        )

    print("=" * 52)

def parse_quantity(quantity):
    """Convert quantity to a positive integer."""
    try:
        qty = int(quantity)
    except ValueError:
        raise ValueError("Quantity must be a valid number.")

    if qty <= 0:
        raise ValueError("Quantity must be greater than zero.")

    return qty

def collect_sale_lines(txn_id):
    """Collect sale products and quantities."""
    products = load_products()
    lines = []

    display_products()
    line_no = 1

    while True:
        sku_id = input("\nEnter SKU (or DONE to finish): ").strip().upper()

        if sku_id == "DONE":
            break

        if sku_id not in products:
            print("Invalid SKU.")
            continue

        product = products[sku_id]

        try:
            qty = parse_quantity(input("Enter quantity: "))
        except ValueError as error:
            print(error)
            continue

        if qty > product["stock_quantity"]:
            print("Insufficient stock.")
            continue

        line = TransactionLine(
            txn_id=txn_id,
            line_no=line_no,
            sku_id=sku_id,
            qty=qty,
            unit_price=product["price"],
            line_discount_pct=Decimal("0"),
            tax_rate=product["tax_rate"],
            line_total=qty * product["price"],
        )

        lines.append(line)
        line_no += 1
        print(f"Added {qty} x {product['product_name']}.")

    return lines



def collect_line_discounts(lines):
    """Collect an optional discount percentage for each sale line."""
    for line in lines:
        while True:
            try:
                discount = Decimal(
                    input(
                        f"Enter line discount percentage for {line.sku_id} "
                        "(0-100, press Enter for 0): "
                    ).strip()
                    or "0"
                )

                if not discount.is_finite() or discount < 0 or discount > 100:
                    print("Discount must be a valid number from 0 to 100.")
                    continue

                line.line_discount_pct = discount
                break
            except (InvalidOperation, ValueError):
                print("Please enter a valid discount percentage.")

    return lines


def calculate_sale_bill(lines):
    """Calculate and display transaction totals."""
    totals = calculate_transaction_totals(lines)

    print("\n========== SALE BILL ==========")

    for line, result in zip(lines, totals["line_results"]):
        print(
            f"{line.sku_id} | Qty: {line.qty} | "
            f"Amount: {money(result['line_total'])}"
        )

    print("-" * 40)
    print(f"Subtotal: {money(totals['subtotal'])}")
    print(f"Discount: {money(totals['discount_total'])}")
    print(f"Tax: {money(totals['tax_total'])}")
    print(f"Grand Total: {money(totals['grand_total'])}")
    print("=" * 40)

    return totals


def collect_tenders(txn_id, grand_total):
    """Collect one or more payment methods."""
    tenders = []
    sequence = 1

    print("\n========== PAYMENT ==========")
    print(f"Amount payable: {money(grand_total)}")

    while True:
        method = input(
            "Payment method (cash/card/upi/gift_card): "
        ).strip().lower()

        if method not in {"cash", "card", "upi", "gift_card"}:
            print("Invalid payment method.")
            continue

        amount_rupees = input("Enter payment amount in rupees: ").strip()

        try:
            amount_decimal = Decimal(amount_rupees)
            if not amount_decimal.is_finite() or amount_decimal <= 0:
                raise ValueError
            amount = int(
                (amount_decimal * 100).quantize(Decimal("1"))
            )
        except (InvalidOperation, ValueError):
            print("Invalid payment amount.")
            continue

        reference = None
        if method != "cash":
            reference = input(
                "Enter payment reference/token: "
            ).strip()

        tenders.append(
            Tender(
                txn_id=txn_id,
                seq=sequence,
                method=method,
                amount=amount,
                reference=reference,
            )
        )
        sequence += 1

        try:
            result = validate_tenders(grand_total, tenders)
            return tenders, result
        except ValueError as error:
            print(f"Payment not complete: {error}")
            another = input(
                "Add another payment? (y/n): "
            ).strip().lower()

            if another != "y":
                return None, None


def create_sale(state):
    """Complete a sale and save it in the appropriate location."""
    print("\n========== NEW SALE ==========")

    txn_id = str(uuid4())
    lines = collect_sale_lines(txn_id)

    if not lines:
        print("No products added. Sale cancelled.")
        return

    lines = collect_line_discounts(lines)
    totals = calculate_sale_bill(lines)

    if totals["manager_approval_required"]:
        print("Manager approval is required for this discount.")
        manager_id = get_manager_approval()

        if not manager_id:
            print("Sale cancelled because approval was not provided.")
            return

        print(f"Discount approved by {manager_id} (demo verification).")

    tenders, payment = collect_tenders(txn_id, totals["grand_total"])

    if tenders is None:
        print("Sale cancelled because payment was not completed.")
        return

    transaction = Transaction(
        txn_id=txn_id,
        store_id=STORE_ID,
        till_id=TILL_ID,
        cashier_id="C001",
        business_date=date.today(),
        status="completed",
        subtotal=totals["subtotal"],
        discount_total=totals["discount_total"],
        tax_total=totals["tax_total"],
        grand_total=totals["grand_total"],
        offline=False,
        change_given=payment["change"],
    )

    offline = input(
        "Is the central service unavailable? (y/n): "
    ).strip().lower() == "y"

    if offline:
        transaction.offline = True
        create_offline_queue()
        store_offline_transaction(transaction, lines, tenders)
        print("Transaction saved to the local SQLite offline queue.")
    else:
        print(
            "Central service is simulated in this Sprint 1 CLI. "
            "Transaction is retained in this session."
        )

    state["transactions"][txn_id] = transaction
    state["lines"][txn_id] = lines
    state["tenders"].extend(tenders)

    for line in lines:
        state["sold_quantities"][(txn_id, line.line_no)] = line.qty

    print("\nSale completed successfully.")
    print(f"Transaction ID: {txn_id}")
    print(f"Grand total: {money(transaction.grand_total)}")
    print(f"Change: {money(payment['change'])}")


def process_return(state):
    """Process receipt-based or no-receipt returns."""
    print("\n========== PROCESS RETURN ==========")
    print("1. Return with receipt")
    print("2. Return without receipt")

    choice = input("Choose return type: ").strip()
    today = date.today()
    return_id = str(uuid4())

    if choice == "1":
        txn_id = input("Enter original transaction ID: ").strip()
        transaction = state["transactions"].get(txn_id)
        lines = state["lines"].get(txn_id, [])

        try:
            validate_return_receipt(transaction, txn_id, lines)

            if transaction.status != "completed":
                raise ValueError("Returns are not allowed for this transaction.")

            validate_return_window(transaction.business_date, today)

            for line in lines:
                remaining = state["sold_quantities"].get(
                    (txn_id, line.line_no), 0
                )
                if remaining > 0:
                    print(
                        f"Line {line.line_no}: {line.sku_id} "
                        f"| Remaining quantity: {remaining}"
                    )

            line_no = get_integer("Enter receipt line number: ")
            original = next(
                (line for line in lines if line.line_no == line_no),
                None,
            )

            if original is None:
                raise ValueError("Invalid receipt line number.")

            remaining = state["sold_quantities"].get((txn_id, line_no), 0)
            if remaining <= 0:
                raise ValueError("No quantity remains for return.")

            qty = get_integer("Enter return quantity: ")
            if qty > remaining:
                raise ValueError(
                    "Return quantity exceeds remaining sold quantity."
                )

            result = calculate_transaction_totals([original])
            original_line_total = result["line_results"][0]["line_total"]

            return_line = create_return_line(
                return_id=return_id,
                original_txn_id=txn_id,
                line_no=line_no,
                original_line_total=original_line_total,
                original_quantity=original.qty,
                qty_returned=qty,
            )

            state["receipt_returns"].append(return_line)
            state["sold_quantities"][(txn_id, line_no)] -= qty
            print(
                f"Return processed. Refund: {money(return_line.refund_amount)}"
            )

        except (ValueError, StopIteration) as error:
            print(f"Return failed: {error}")

    elif choice == "2":
        try:
            mobile = input("Customer mobile number: ").strip()
            sku_id = input("Enter product SKU: ").strip().upper()
            products = load_products()

            if sku_id not in products:
                raise ValueError("Unknown product SKU.")

            qty = get_integer("Enter return quantity: ")
            refund = int(Decimal(products[sku_id]["price"]) * qty)

            # Create the return first to validate the mobile number,
            # SKU, quantity, and refund amount.
            return_item = create_no_receipt_return(
                return_id=return_id,
                customer_mobile=mobile,
                sku_id=sku_id,
                qty_returned=qty,
                refund_amount=refund,
                till_id=TILL_ID,
                business_date=today,
            )

            # Retrieve previous returns from SQLite, including records
            # created during earlier CLI sessions.
            previous_returns = get_customer_no_receipt_returns(
                customer_mobile=mobile,
                business_date=today,
                db_path=DEFAULT_DB_PATH,
            )

            manager_approved = False

            if refund > 100000:
                print("Manager approval required for refund above ₹1,000.")
                manager_approved = get_manager_approval() is not None

            # Validate the daily ₹2,000 limit using persistent history.
            validate_no_receipt_return_limits(
                mobile,
                refund,
                today,
                previous_returns,
                manager_approved,
            )

            # Save only after all validations pass.
            store_no_receipt_return(
                return_item,
                db_path=DEFAULT_DB_PATH,
            )

            # Keep the current session list for EOD reconciliation.
            state["no_receipt_returns"].append(return_item)

            print(
                f"No-receipt return processed. Refund: {money(refund)}"
            )

        except (ValueError, sqlite3.Error) as error:
            print(f"Return failed: {error}")

    else:
        print("Invalid return option.")


def void_sale(state):
    """Void a completed transaction using manager approval."""
    print("\n========== VOID TRANSACTION ==========")

    txn_id = input("Enter transaction ID: ").strip()
    transaction = state["transactions"].get(txn_id)

    if transaction is None:
        print("Transaction not found in this CLI session.")
        return

    has_processed_return = any(
        item.original_txn_id == txn_id
        for item in state["receipt_returns"]
    )

    if has_processed_return:
        print("Void failed: this transaction already has a processed return.")
        return

    manager_id = input("Manager ID: ").strip()
    manager_pin = input("Manager PIN: ").strip()
    reason = input("Reason for void: ").strip()

    try:
        approval = void_transaction(
            transaction=transaction,
            current_business_date=date.today(),
            manager_id=manager_id,
            manager_pin=manager_pin,
            approval_log_id=len(state["approval_logs"]) + 1,
            reason_code=reason,
            verify_manager=lambda user, pin: (
                user == DEMO_MANAGER_ID and pin == DEMO_MANAGER_PIN
            ),
        )
        state["approval_logs"].append(approval)
        print(f"Transaction {txn_id} successfully voided.")

    except ValueError as error:
        print(f"Void failed: {error}")


def display_transaction_details(state):
    """Display a transaction and its payment details."""
    txn_id = input("Enter transaction ID: ").strip()
    transaction = state["transactions"].get(txn_id)

    if transaction is None:
        print("Transaction not found in this CLI session.")
        return

    print("\n========== TRANSACTION DETAILS ==========")
    print(f"Transaction ID: {transaction.txn_id}")
    print(f"Status: {transaction.status}")
    print(f"Business date: {transaction.business_date}")
    print(f"Subtotal: {money(transaction.subtotal)}")
    print(f"Discount: {money(transaction.discount_total)}")
    print(f"Tax: {money(transaction.tax_total)}")
    print(f"Grand total: {money(transaction.grand_total)}")
    print(f"Offline: {transaction.offline}")

    print("\nItems:")
    for line in state["lines"].get(txn_id, []):
        print(
            f"{line.sku_id} | Quantity: {line.qty} | "
            f"Unit price: {money(line.unit_price)}"
        )

    print("\nPayments:")
    for tender in state["tenders"]:
        if tender.txn_id == txn_id:
            print(
                f"{tender.method} | {money(tender.amount)} | "
                f"Reference: {tender.reference or '-'}"
            )


def display_offline_queue():
    """Display pending offline transaction information."""
    try:
        create_offline_queue()
        pending = get_pending_transactions()

        print("\n========== OFFLINE QUEUE STATUS ==========")
        print(f"Pending transactions: {len(pending)}")

        if not pending:
            print("No pending offline transactions.")
            return

        for row in pending:
            print(f"Transaction ID: {row['txn_id']}")

    except (ValueError, KeyError, OSError) as error:
        print(f"Unable to read offline queue: {error}")


def simulated_central_sender(transaction, lines, tenders):
    """Sprint 1 demonstration callback, not a real central API."""
    print(f"Simulated central sync: {transaction.txn_id}")


def sync_offline_queue():
    """Attempt synchronization of pending offline transactions."""
    try:
        result = synchronize_pending_transactions(
            existing_ids=set(),
            send_to_central=simulated_central_sender,
            db_path=DEFAULT_DB_PATH,
        )

        print("\n========== SYNCHRONIZATION RESULT ==========")
        print(f"Synced: {len(result['synced'])}")
        print(f"Duplicates: {len(result['duplicates'])}")
        print(f"Rejected: {len(result['rejected'])}")

    except Exception as error:
        print(f"Synchronization failed: {error}")


def end_of_day_reconciliation(state):
    """Display the end-of-day till reconciliation."""
    try:
        results = reconcile_end_of_day(
            list(state["transactions"].values()),
            state["tenders"],
            state["receipt_returns"],
            state["no_receipt_returns"],
        )

        print("\n========== END OF DAY RECONCILIATION ==========")

        if not results:
            print("No completed transactions to reconcile.")
            return

        for result in results:
            print(f"\nTill: {result['till_id']}")
            print(f"Business date: {result['business_date']}")
            print(f"Sales: {money(result['sales_total'])}")
            print(f"Refunds: {money(result['refund_total'])}")
            print(f"Tenders: {money(result['tender_total'])}")
            print(f"Net sales: {money(result['net_sales'])}")
            print(f"Net tenders: {money(result['net_tenders'])}")
            print(f"Difference: {money(result['difference'])}")
            print(
                "Status: "
                + ("BALANCED" if result["balanced"] else "NOT BALANCED")
            )

    except (ValueError, KeyError) as error:
        print(f"Reconciliation failed: {error}")
