
from sqlalchemy import inspect, text

from pos.central.database import engine
from pos.central.models import (
    Txn,
    TxnLine,
    Tender,
    ApprovalLog,
    ReturnLine,
)

models = [Txn, TxnLine, Tender, ApprovalLog, ReturnLine]

print("\nSQLAlchemy Models:")

for model in models:
    print(f"\nTable: {model.__tablename__}")
    print("Columns:", list(model.__table__.columns.keys()))

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT DATABASE()"))
        print("\nConnected Database:", result.scalar())

        inspector = inspect(engine)

        print("\nMySQL Table Verification:")

        for model in models:
            table_name = model.__tablename__

            if inspector.has_table(table_name):
                print(f"SUCCESS: {table_name} table exists!")
            else:
                print(f"ERROR: {table_name} table not found!")

except Exception as error:
    print("\nDatabase connection failed:", error)
