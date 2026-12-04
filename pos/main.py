
from pos.till.menu import display_menu, get_menu_choice

from pos.till.cli import (
    create_sale,
    display_products,
    process_return,
    void_sale,
    display_transaction_details,
    display_offline_queue,
    sync_offline_queue,
    end_of_day_reconciliation,
)


def create_pos_state():
    """Keep transaction information during the current CLI session."""
    return {
        "transactions": {},
        "lines": {},
        "tenders": [],
        "receipt_returns": [],
        "no_receipt_returns": [],
        "approval_logs": [],
        "sold_quantities": {},
    }


def run_pos():
    """Start the Retail POS application."""
    state = create_pos_state()

    print("\nWelcome to RETAIL POS SYSTEM")

    while True:
        display_menu()
        choice = get_menu_choice()

        if choice == "1":
            create_sale(state)

        elif choice == "2":
            display_products()

        elif choice == "3":
            process_return(state)

        elif choice == "4":
            void_sale(state)

        elif choice == "5":
            display_transaction_details(state)

        elif choice == "6":
            display_offline_queue()

            sync_choice = input(
                "Attempt offline synchronization? (y/n): "
            ).strip().lower()

            if sync_choice == "y":
                sync_offline_queue()

        elif choice == "7":
            end_of_day_reconciliation(state)

        elif choice == "0":
            print("\nThank you for using RETAIL POS SYSTEM.")
            print("Application closed.")
            break


if __name__ == "__main__":
    run_pos()
