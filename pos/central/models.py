
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint

db=SQLAlchemy()

class TxnModel(db.Model):
    __tablename__="txn"
    __table_args__=(
        CheckConstraint(
            "status In ('open','completed','voided','returned','partially_returned')",
            name="check_txn_status",

        ),

    )
    txn_id=db.Column(db.String(36), primary_key=True)
    store_id=db.Column(db.String(20), nullable=False)
    till_id=db.Column(db.String(20), nullable=False)
    cashier_id=db.Column(db.String(30), nullable=False)
    business_date=db.Column(db.Date, nullable=False)
    status=db.Column(db.String(25), nullable=False, default="open")
    subtotal=db.Column(db.Numeric(12, 2), nullable=False, default=0)
    discount_total=db.Column(db.Numeric(12, 2), nullable=False, default=0)
    tax_total=db.Column(db.Numeric(12, 2), nullable=False, default=0)
    grand_total=db.Column(db.Numeric(12, 2), nullable=False, default=0)
    offline=db.Column(db.Boolean, nullable=False, default=False)
    synced_at=db.Column(db.DateTime, nullable=True)