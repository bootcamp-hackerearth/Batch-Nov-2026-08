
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
        print(error)
