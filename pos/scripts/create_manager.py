
import os
import sys
import getpass

PROJECT_ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from pos.central import create_app
from pos.central.extensions import db
from pos.central.models.user import User


def main():
    app = create_app()

    with app.app_context():
        print("\nPOS Central - Manager Account Creation")
        print("--------------------------------------")

        username = input("Enter manager username: ").strip()

        if not username:
            print("Username cannot be empty.")
            return

        existing = User.query.filter_by(username=username).first()

        if existing:
            print("Username already exists.")
            return

        password = getpass.getpass("Enter manager password: ")
        confirm_password = getpass.getpass("Confirm manager password: ")

        if len(password) < 12:
            print("Password must contain at least 12 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        manager = User(
            username=username,
            role="manager",
            is_active=True
        )

        manager.set_password(password)

        try:
            db.session.add(manager)
            db.session.commit()

            print("\nManager account created successfully!")
            print(f"Username: {manager.username}")
            print(f"Role: {manager.role}")
            print(f"User ID: {manager.user_id}")

        except Exception as error:
            db.session.rollback()
            print(f"Failed to create manager account: {error}")


if __name__ == "__main__":
    main()
