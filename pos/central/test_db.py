import sys
from pathlib import Path

# Add the project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from sqlalchemy import text

from pos.central import create_app
from pos.central.extensions import db


app = create_app()


with app.app_context():
    try:
        result = db.session.execute(
            text("SELECT DATABASE(), VERSION()")
        ).fetchone()

        print("MySQL connection successful!")
        print("Database:", result[0])
        print("MySQL version:", result[1])

    except Exception as error:
        print("MySQL connection failed!")
        print("Error:", error)

    finally:
        db.session.remove()
