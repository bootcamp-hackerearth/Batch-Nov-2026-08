
import sys
from pathlib import Path
import getpass

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from pos.central import create_app
from pos.central.extensions import db
from pos.central.models.user import User


def create_cashier():
    app = create_app()

    with app.app_context():
        print("\nPOS Central - Cashier Account Creation")
        print("--------------------------------------")

        username = input("Enter cashier username: ").strip()

        if not username:
            print("Username cannot be empty.")
            return

        existing_user = User.query.filter_by(
            username=username
        ).first()

        if existing_user:
            print("This username already exists.")
            return

        cashier_id = input("Enter cashier ID: ").strip()

        if not cashier_id:
            print("Cashier ID cannot be empty.")
            return

        existing_cashier = User.query.filter_by(
            cashier_id=cashier_id
        ).first()

        if existing_cashier:
            print("This cashier ID is already assigned.")
            return

        password = getpass.getpass("Enter cashier password: ")
        confirm_password = getpass.getpass("Confirm cashier password: ")

        if password != confirm_password:
            print("Passwords do not match.")
            return

        if len(password) < 12:
            print("Password must contain at least 12 characters.")
            return

        cashier = User(
            username=username,
            role="cashier",
            cashier_id=cashier_id,
            is_active=True
        )

        cashier.set_password(password)

        try:
            db.session.add(cashier)
            db.session.commit()

            print("\nCashier account created successfully!")
            print("Username:", cashier.username)
            print("Role:", cashier.role)
            print("Cashier ID:", cashier.cashier_id)
            print("User ID:", cashier.user_id)

        except Exception:
            db.session.rollback()
            print("Unable to create cashier account.")
            raise


if __name__ == "__main__":
    create_cashier()
