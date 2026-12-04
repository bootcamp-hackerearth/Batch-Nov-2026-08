
from datetime import date
from dbm import error
from unittest import result

from pos.domain.models import Transaction, Tender
from pos.domain.sales import complete_sale, void_transaction
from pos.domain.returns import create_return, validate_return_window
from pos.reports.reconciliation import reconcile_day


transactions = {}
all_tenders = []
refunds = []
change_amount = 0

products = [
    {"stock": "P101", "name": "Rice", "price": 60},
    {"stock": "P102", "name": "Sugar", "price": 45},
    {"stock": "P103", "name": "Milk", "price": 30},
    {"stock": "P104", "name": "Bread", "price": 40}
]


def show_menu():

    print("\n==========================================")
    print("             RETAIL POS SYSTEM")
    print("==========================================")
    print("1. New Sale")
    print("2. View Products")
    print("3. Process Return")
    print("4. Void Transaction")
    print("5. View Transaction Details")
    print("6. Offline Queue Status")
    print("7. End of Day Reconciliation")
    print("0. Exit")
    print("==========================================")


def new_sale():

    print("\n--- NEW SALE ---")

    txn_id = input("Enter Transaction ID: ")
    cashier_id = input("Enter Cashier ID: ")

    if not txn_id or not cashier_id:
        print("Transaction ID and Cashier ID are required")
        return

    if txn_id in transactions:
        print("Transaction ID already exists")
        return

    view_products()

    stock = input("Enter Product : ")

    product = None

    for item in products:
        if item["stock"] == stock:
            product = item
            break

    if product is None:
        print("Product not found")
        return

    qty = int(input("Enter Quantity: "))

    if qty <= 0:
        print("Quantity must be greater than zero")
        return

    subtotal = product["price"] * qty * 100

    print("Total Amount:", subtotal // 100, "rupees")

    payment_method = input(
        "Enter Payment Method (cash/card/upi/gift_card): "
    ).lower()

    payment_amount = int(
        input("Enter Payment Amount in rupees: ")
    ) * 100

    reference = None

    if payment_method != "cash":
        reference = input("Enter payment reference/token: ")

    offline_choice = input("Is the POS offline? (y/n): ").lower()
    is_offline = offline_choice == "y"

    txn = Transaction(
        txn_id=txn_id,
        store_id="S001",
        till_id="T01",
        cashier_id=cashier_id,
        business_date=date.today(),
        status="open",
        subtotal=subtotal,
        discount_total=0,
        tax_total=0,
        grand_total=subtotal,
        offline=is_offline
    )

    tender = Tender(
        txn_id=txn_id,
        seq=1,
        method=payment_method,
        amount=payment_amount,
        reference=reference
    )

    result = complete_sale(txn, [tender])

    transactions[txn_id] = {
        "transaction": txn,
        "lines": [
            {
                "line_no": 1,
                "stock_id": stock,
                "qty": qty,
                "unit_price": product["price"] * 100
            }
        ],
        "returned_qty": 0
    }

    all_tenders.append(tender)

    if is_offline:
        from pos.till.offline_queue import save_transaction
        save_transaction(txn)

    print("\nSale completed successfully")
    print(result)


def view_products():

    print("\n--- PRODUCT LIST ---")

    for product in products:
        print(
            product["stock"],
            "-",
            product["name"],
            "- Rs.",
            product["price"]
        )


def process_return():

    print("\n--- PROCESS RETURN ---")

    txn_id = input("Enter Original Transaction ID: ")

    if txn_id not in transactions:
        print("Transaction not found in this session")
        return

    sale = transactions[txn_id]
    txn = sale["transaction"]

    if txn.status != "completed":
        print("Only completed transactions can be returned")
        return

    validate_return_window(txn.business_date)

    qty = int(input("Enter Return Quantity: "))

    original_line = sale["lines"][0]

    remaining_qty = original_line["qty"] - sale["returned_qty"]

    if qty <= 0 or qty > remaining_qty:
        print("Invalid return quantity")
        return

    result = create_return(
        txn_id,
        sale["lines"],
        1,
        qty
    )

    sale["returned_qty"] += qty
    refunds.append(result["refund_amount"])

    print("Return processed successfully")
    print("Original Transaction:", result["original_txn_id"])
    print("Line Number:", result["line_no"])
    print("Quantity Returned:", result["qty_returned"])
    print("Refund Amount: Rs.", result["refund_amount"] / 100)

def void_sale():

    print("\n--- VOID TRANSACTION ---")

    txn_id = input("Enter Transaction ID: ")

    if txn_id not in transactions:
        print("Transaction not found")
        return

    manager_id = input("Enter Manager ID: ")

    txn = transactions[txn_id]["transaction"]

    result = void_transaction(
        txn,
        manager_id,
        date.today()
    )

    print(result)


def view_transaction_details():

    print("\n--- TRANSACTION DETAILS ---")

    txn_id = input("Enter Transaction ID: ")

    if txn_id not in transactions:
        print("Transaction not found")
        return

    sale = transactions[txn_id]
    txn = sale["transaction"]

    print("Transaction ID:", txn.txn_id)
    print("Store ID:", txn.store_id)
    print("Till ID:", txn.till_id)
    print("Cashier ID:", txn.cashier_id)
    print("Business Date:", txn.business_date)
    print("Status:", txn.status)
    print("Grand Total: Rs.", txn.grand_total / 100)
    print("Returned Quantity:", sale["returned_qty"])


def offline_queue_status():

    print("\n--- OFFLINE QUEUE STATUS ---")

    from pos.till.offline_queue import get_pending_transactions

    pending = get_pending_transactions()

    print("Pending Transactions:", len(pending))

    for txn in pending:
        print(txn)


def end_of_day_reconciliation():

    print("\n--- END OF DAY RECONCILIATION ---")

    txn_list = []

    for sale in transactions.values():
        txn_list.append(sale["transaction"])

    result = reconcile_day(
        txn_list,
        refunds,
        all_tenders,
        change_amount
    )

    print("Completed Sales:", result["completed_sales"])
    print("Total Refunds:", result["total_refunds"])
    print("Expected Amount:", result["expected_amount"])
    print("Actual Amount:", result["actual_amount"])
    print("Difference:", result["difference"])

    if result["matched"]:
        print("Reconciliation Matched")
    else:
        print("Reconciliation Not Matched")


def main():

    while True:

        show_menu()

        choice = input("Enter your choice: ")

        try:
            if choice == "1":
                new_sale()

            elif choice == "2":
                view_products()

            elif choice == "3":
                process_return()

            elif choice == "4":
                void_sale()

            elif choice == "5":
                view_transaction_details()

            elif choice == "6":
                offline_queue_status()

            elif choice == "7":
                end_of_day_reconciliation()

            elif choice == "0":
                print("Thank you for using Retail POS System!")
                break

            else:
                raise ValueError("Invalid menu choice")

        except (ValueError, KeyError, TypeError) as error:
            print("Error:", error)

        else:
            print("Operation completed.")

        finally:
            print("Menu operation finished.")


if __name__ == "__main__":
    main()
