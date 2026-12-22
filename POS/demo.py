from datetime import date
from decimal import Decimal

from sqlalchemy import select

from pos.central.database import SessionLocal
from pos.central.models.txn import Txn


def demonstrate_crud():

    db = SessionLocal()

    try:
        # CREATE
        print("\n--- CREATE ---")

        txn = Txn(
            store_id="S001",
            till_id="T01",
            cashier_id="DEMO001",
            business_date=date.today(),
            status="open",
            subtotal=Decimal("500.00"),
            discount_total=Decimal("0.00"),
            tax_total=Decimal("25.00"),
            grand_total=Decimal("525.00"),
            offline=False,
        )

        db.add(txn)
        db.commit()

        txn_id = txn.txn_id
        print("Transaction created:", txn_id)

       
    except Exception as error:
        db.rollback()
        print("Error:", error)

    finally:
        db.close()


if __name__ == "__main__":
    demonstrate_crud()
