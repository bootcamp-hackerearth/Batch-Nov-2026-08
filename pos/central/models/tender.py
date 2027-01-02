
from sqlalchemy import CheckConstraint, ForeignKey
from pos.central.extensions import db


class Tender(db.Model):
    __tablename__ = "tender"

    txn_id = db.Column(
        db.String(36),
        ForeignKey("txn.txn_id"),
        primary_key=True
    )

    seq = db.Column(
        db.Integer,
        primary_key=True
    )

    method = db.Column(db.String(20), nullable=False)

    amount = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    reference = db.Column(db.String(255), nullable=True)

    __table_args__ = (
        CheckConstraint(
            "method IN ('cash', 'card', 'upi', 'gift_card')",
            name="ck_tender_method"
        ),
        CheckConstraint(
            "amount > 0",
            name="ck_tender_amount"
        ),
    )
    transaction = db.relationship(
    "Txn",
    back_populates="tenders"
    )

    def __repr__(self):
        return f"<Tender {self.txn_id} - {self.method}>"
