
def display_menu():
    """Display the main POS cashier menu."""

    print("\n" + "=" * 45)
    print("          RETAIL POS SYSTEM")
    print("=" * 45)

    print("1. New Sale")
    print("2. View Products")
    print("3. Process Return")
    print("4. Void Transaction")
    print("5. View Transaction Details")
    print("6. Offline Queue Status")
    print("7. End of Day Reconciliation")
    print("0. Exit")

    print("=" * 45)


def get_menu_choice():
    """Get and validate the cashier's menu choice."""

    valid_choices = ["0", "1", "2", "3", "4", "5", "6", "7"]

    while True:
        choice = input("Enter your choice: ").strip()

        if choice in valid_choices:
            return choice

        print("Invalid choice. Please enter a number from 0 to 7.")
