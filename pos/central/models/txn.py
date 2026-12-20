
from sqlalchemy import CheckConstraint
from pos.central.extensions import db


class Txn(db.Model):
    __tablename__ = "txn"

    txn_id = db.Column(db.String(36), primary_key=True)
    store_id = db.Column(db.String(50), nullable=False)
    till_id = db.Column(db.String(50), nullable=False)
    cashier_id = db.Column(db.String(50), nullable=False)

    business_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(30), nullable=False)

    subtotal = db.Column(db.Numeric(12, 2), nullable=False)
    discount_total = db.Column(db.Numeric(12, 2), nullable=False)
    tax_total = db.Column(db.Numeric(12, 2), nullable=False)
    grand_total = db.Column(db.Numeric(12, 2), nullable=False)

    offline = db.Column(
        db.Boolean,
        nullable=False,
        default=False
    )

    synced_at = db.Column(db.DateTime, nullable=True)

    # Relationship with transaction lines
    lines = db.relationship(
        "TxnLine",
        backref="transaction",
        lazy=True
    )
    tenders = db.relationship(
    "Tender",
    back_populates="transaction",
    lazy=True
    )
    approval_logs = db.relationship(
    "ApprovalLog",
    back_populates="transaction",
    lazy=True
   )
    

    __table_args__ = (
    CheckConstraint(
        "status IN ('open', 'completed', 'cancelled', "
        "'voided', 'partially_returned', 'returned')",
        name="ck_txn_status"
    ),
     )

    def __repr__(self):
        return f"<Txn {self.txn_id} - {self.status}>"
