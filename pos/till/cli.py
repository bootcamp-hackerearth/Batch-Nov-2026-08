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
from pos.sync.offline_queue import update_stored_transaction
from pos.domain.voids import void_transaction
from pos.till.product_loader import load_products
from pos.sync.offline_queue import (
    DEFAULT_DB_PATH,
    create_offline_queue,
    store_completed_transaction,
    store_offline_transaction,
    get_completed_transaction,
    get_pending_transactions,
    get_total_returned_quantity,
    store_receipt_return,
    get_customer_no_receipt_returns,
    store_no_receipt_return,
    is_offline_session_expired,
)
from pos.sync.sync_service import synchronize_pending_transactions
from pos.reports.reconciliation import reconcile_end_of_day
from pos.promotions.promotion_engine import apply_automatic_promotions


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
    """Allow cashier to apply manual discounts only when needed."""

    choice = input(
        "\nDo you want to apply a manual discount? (y/n): "
    ).strip().lower()

    if choice != "y":
        print("No additional manual discount applied.")
        return lines

    sku_map = {line.sku_id: line for line in lines}

    while True:
        sku_id = input(
            "Enter SKU for manual discount (DONE to finish): "
        ).strip().upper()

        if sku_id == "DONE":
            break

        if sku_id not in sku_map:
            print("Invalid SKU. Please enter a product in this sale.")
            continue

        line = sku_map[sku_id]

        try:
            discount = Decimal(
                input("Enter manual discount percentage: ").strip()
            )

            if (
                not discount.is_finite()
                or discount < 0
                or discount > 100 - line.line_discount_pct
            ):
                print("Invalid discount percentage.")
                continue

            if discount == 0:
                continue

            reason = collect_discount_reason()

            line.line_discount_pct += discount

            if line.discount_reason:
                line.discount_reason += f" + {reason}"
            else:
                line.discount_reason = reason

            print(f"Manual discount applied to {sku_id}.")

        except (InvalidOperation, ValueError):
            print("Please enter a valid discount percentage.")

    return lines

def collect_discount_reason():
    """Collect the reason for applying a discount."""

    reasons = {
        "1": "promotional_offer",
        "2": "damaged_packaging",
        "3": "near_expiry",
        "4": "customer_loyalty",
        "5": "other",
    }

    print("\n========== DISCOUNT REASON ==========")
    print("1. Promotional Offer")
    print("2. Damaged Packaging")
    print("3. Near Expiry Product")
    print("4. Customer Loyalty")
    print("5. Other")

    while True:
        choice = input("Select discount reason: ").strip()

        if choice in reasons:
            if choice == "5":
                explanation = input("Enter reason: ").strip()
                if not explanation:
                    print("Please enter an explanation.")
                    continue
                return f"other: {explanation}"

            return reasons[choice]

        print("Invalid choice. Please select 1-5.")
def calculate_sale_bill(lines):
    """Calculate and display transaction totals."""

    totals = calculate_transaction_totals(lines)

    print("\n========== SALE BILL ==========")

    for line, result in zip(lines, totals["line_results"]):
        print(
            f"{line.sku_id} | Qty: {line.qty} | "
            f"Discount: {line.line_discount_pct}% | "
            f"Reason: {line.discount_reason or 'None'} | "
            f"Amount: {money(result['line_total'])}"
        )

    print("-" * 40)
    print(f"Subtotal: {money(totals['subtotal'])}")
    print(f"Discount: {money(totals['discount_total'])}")
    print(f"Tax: {money(totals['tax_total'])}")
    print(f"Grand Total: {money(totals['grand_total'])}")
    print("=" * 40)

    return totals



def collect_tenders(txn_id, grand_total, cash_only=False):
    """Collect one or more payment methods."""
    tenders = []
    sequence = 1

    print("\n========== PAYMENT ==========")
    print(f"Amount payable: {money(grand_total)}")

    if cash_only:
        print("OFFLINE TIME LIMIT EXCEEDED: Cash payments only.")

    while True:
        method = input(
            "Payment method (cash/card/upi/gift_card): "
        ).strip().lower()

        if method not in {"cash", "card", "upi", "gift_card"}:
            print("Invalid payment method.")
            continue

        # Restrict payment methods after the offline time limit.
        if cash_only and method != "cash":
            print(
                "Payment rejected. Only cash is allowed "
                "after the offline time limit."
            )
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
    """Complete a sale and save it permanently and, if offline, to the queue."""
    print("\n========== NEW SALE ==========")

    txn_id = str(uuid4())
    lines = collect_sale_lines(txn_id)

    if not lines:
        print("No products added. Sale cancelled.")
        return

    lines = apply_automatic_promotions(lines)

    print("\n========== AUTOMATIC PROMOTIONS ==========")
    for line in lines:
        if line.line_discount_pct > 0:
            print(
                f"{line.sku_id}: "
                f"{line.line_discount_pct}% automatic discount applied "
                f"({line.discount_reason})"
            )
        else:
            print(f"{line.sku_id}: No automatic promotion applied.")

    print("\n========== MANUAL DISCOUNT ==========")
    lines = collect_line_discounts(lines)

    totals = calculate_sale_bill(lines)

    if totals["manager_approval_required"]:
        print("Manager approval is required for this discount.")
        manager_id = get_manager_approval()

        if not manager_id:
            print("Sale cancelled because approval was not provided.")
            return

        print(f"Discount approved by {manager_id} (demo verification).")

    # Check whether the central service is unavailable.
    offline = (
        input("Is the central service unavailable? (y/n): ")
        .strip()
        .lower()
        == "y"
    )

    # Check whether the offline session exceeded four hours.
    cash_only = (
        offline
        and is_offline_session_expired(DEFAULT_DB_PATH)
    )

    if cash_only:
        print(
            "Offline session time limit exceeded. "
            "Only cash payments are allowed."
        )

    tenders, payment = collect_tenders(
        txn_id,
        totals["grand_total"],
        cash_only=cash_only,
    )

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
        offline=offline,
        change_given=payment["change"],
    )

    try:
        # Save every completed sale to permanent transaction history.
        store_completed_transaction(
            transaction,
            lines,
            tenders,
            db_path=DEFAULT_DB_PATH,
        )

        # Save offline sales additionally to the synchronization queue.
        if offline:
            store_offline_transaction(
                transaction,
                lines,
                tenders,
                db_path=DEFAULT_DB_PATH,
            )
            print(
                "Transaction saved to permanent history "
                "and offline queue."
            )
        else:
            print("Transaction saved to permanent local history.")
            print(
                "Central service integration is not yet available. "
                "No central synchronization was performed."
            )

    except (ValueError, OSError, sqlite3.Error) as error:
        print(f"Unable to save transaction: {error}")
        return

    # Retain the transaction in current CLI session state.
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

        try:
            # First retrieve the original sale from permanent storage.
            record = get_completed_transaction(
                txn_id,
                db_path=DEFAULT_DB_PATH,
            )

            if record is not None:
                transaction = record["transaction"]
                lines = record["lines"]
                persistent_transaction = True
            else:
                # Fallback for older transactions in the current session.
                transaction = state["transactions"].get(txn_id)
                lines = state["lines"].get(txn_id, [])
                persistent_transaction = False

            validate_return_receipt(transaction, txn_id, lines)

            if transaction.status != "completed":
                raise ValueError(
                    "Returns are not allowed for this transaction."
                )

            validate_return_window(
                transaction.business_date,
                today,
            )

            print("\nAvailable receipt lines:")

            for line in lines:
                if persistent_transaction:
                    already_returned = get_total_returned_quantity(
                        txn_id,
                        line.line_no,
                        db_path=DEFAULT_DB_PATH,
                    )
                else:
                    already_returned = sum(
                        item.qty_returned
                        for item in state["receipt_returns"]
                        if item.original_txn_id == txn_id
                        and item.line_no == line.line_no
                    )

                remaining = line.qty - already_returned

                if remaining > 0:
                    print(
                        f"Line {line.line_no}: {line.sku_id} "
                        f"| Remaining quantity: {remaining}"
                    )

            line_no = get_integer("Enter receipt line number: ")

            original = next(
                (
                    line
                    for line in lines
                    if line.line_no == line_no
                ),
                None,
            )

            if original is None:
                raise ValueError("Invalid receipt line number.")

            if persistent_transaction:
                already_returned = get_total_returned_quantity(
                    txn_id,
                    line_no,
                    db_path=DEFAULT_DB_PATH,
                )
            else:
                already_returned = sum(
                    item.qty_returned
                    for item in state["receipt_returns"]
                    if item.original_txn_id == txn_id
                    and item.line_no == line_no
                )

            remaining = original.qty - already_returned

            if remaining <= 0:
                raise ValueError(
                    "No quantity remains for return."
                )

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

            # Persist the return in SQLite.
            store_receipt_return(
                return_line,
                db_path=DEFAULT_DB_PATH,
            )

            # Also retain it in current session for EOD reconciliation.
            state["receipt_returns"].append(return_line)

            # Update the session quantity if it exists.
            state["sold_quantities"][(txn_id, line_no)] = remaining - qty

            print(
                f"Return processed successfully. "
                f"Refund: {money(return_line.refund_amount)}"
            )

        except (ValueError, StopIteration, sqlite3.Error, OSError) as error:
            print(f"Return failed: {error}")

    elif choice == "2":
        try:
            mobile = input("Customer mobile number: ").strip()
            sku_id = input("Enter product SKU: ").strip().upper()

            products = load_products()

            if sku_id not in products:
                raise ValueError("Unknown product SKU.")

            qty = get_integer("Enter return quantity: ")

            refund = int(
                Decimal(products[sku_id]["price"]) * qty
            )

            return_item = create_no_receipt_return(
                return_id=return_id,
                customer_mobile=mobile,
                sku_id=sku_id,
                qty_returned=qty,
                refund_amount=refund,
                till_id=TILL_ID,
                business_date=today,
            )

            # Read previous returns from persistent SQLite storage.
            previous_returns = get_customer_no_receipt_returns(
                customer_mobile=mobile,
                business_date=today,
                db_path=DEFAULT_DB_PATH,
            )

            manager_approved = False

            if refund > 100000:
                print(
                    "Manager approval required for refund above ₹1,000."
                )
                manager_approved = get_manager_approval() is not None

                if not manager_approved:
                    raise ValueError(
                        "Manager approval is required for this return."
                    )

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

            state["no_receipt_returns"].append(return_item)

            print(
                "No-receipt return processed successfully. "
                f"Refund: {money(refund)}"
            )

        except (ValueError, sqlite3.Error, OSError) as error:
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

    previous_status = transaction.status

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

        # Save the updated voided status in SQLite.
        update_stored_transaction(
            transaction,
            db_path=DEFAULT_DB_PATH,
        )

        state["approval_logs"].append(approval)

        print(f"Transaction {txn_id} successfully voided.")

    except (ValueError, sqlite3.Error, OSError) as error:
        # Restore the original status if database saving fails.
        transaction.status = previous_status
        print(f"Void failed: {error}")


def display_transaction_details(state):
    """Display transaction details from session or SQLite storage."""

    txn_id = input("Enter transaction ID: ").strip()

    # First check the current session.
    transaction = state["transactions"].get(txn_id)

    if transaction is not None:
        lines = state["lines"].get(txn_id, [])
        tenders = [
            tender
            for tender in state["tenders"]
            if tender.txn_id == txn_id
        ]

    else:
        # If not in the current session, retrieve from SQLite.
        try:
            record = get_completed_transaction(
                txn_id,
                db_path=DEFAULT_DB_PATH,
            )
        except (ValueError, sqlite3.Error, OSError) as error:
            print(f"Unable to retrieve transaction: {error}")
            return

        if record is None:
            print("Transaction not found.")
            return

        transaction = record["transaction"]
        lines = record["lines"]
        tenders = record["tenders"]

    print("\n========== TRANSACTION DETAILS ==========")
    print(f"Transaction ID: {transaction.txn_id}")
    print(f"Status: {transaction.status}")
    print(f"Business date: {transaction.business_date}")
    print(f"Subtotal: {money(transaction.subtotal)}")
    print(f"Discount: {money(transaction.discount_total)}")
    print(f"Tax: {money(transaction.tax_total)}")
    print(f"Grand total: {money(transaction.grand_total)}")
    print(f"Change: {money(transaction.change_given)}")
    print(f"Offline: {transaction.offline}")

    print("\nItems:")

    for line in lines:
        print(
            f"{line.sku_id} | "
            f"Quantity: {line.qty} | "
            f"Unit price: {money(line.unit_price)} | "
            f"Discount: {line.line_discount_pct}% | "
            f"Reason: {line.discount_reason or 'No discount'}"
        )

    print("\nPayments:")

    for tender in tenders:
        print(
            f"{tender.method} | "
            f"{money(tender.amount)} | "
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
