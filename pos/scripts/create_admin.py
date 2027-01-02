
import sys
from pathlib import Path
import getpass

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from pos.central import create_app
from pos.central.extensions import db
from pos.central.models.user import User


def create_admin():
    app = create_app()

    with app.app_context():
        print("\nPOS Central - Admin Account Creation")
        print("------------------------------------")

        username = input("Enter admin username: ").strip()

        if not username:
            print("Username cannot be empty.")
            return

        existing_user = User.query.filter_by(
            username=username
        ).first()

        if existing_user:
            print("This username already exists.")
            return

        password = getpass.getpass("Enter admin password: ")
        confirm_password = getpass.getpass(
            "Confirm admin password: "
        )

        if password != confirm_password:
            print("Passwords do not match.")
            return

        if len(password) < 12:
            print("Password must contain at least 12 characters.")
            return

        admin = User(
            username=username,
            role="admin",
            is_active=True
        )

        admin.set_password(password)

        try:
            db.session.add(admin)
            db.session.commit()

            print("\nAdmin account created successfully!")
            print("Username:", admin.username)
            print("Role:", admin.role)
            print("User ID:", admin.user_id)

        except Exception:
            db.session.rollback()
            print("Unable to create admin account.")
            raise


if __name__ == "__main__":
    create_admin()
