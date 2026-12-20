
from sqlalchemy import CheckConstraint, ForeignKey
from pos.central.extensions import db


class TxnLine(db.Model):
    __tablename__ = "txn_line"

    txn_id = db.Column(
        db.String(36),
        ForeignKey("txn.txn_id"),
        primary_key=True
    )

    line_no = db.Column(
        db.Integer,
        primary_key=True
    )

    sku_id = db.Column(db.String(50), nullable=False)

    qty = db.Column(db.Integer, nullable=False)

    unit_price = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    line_discount_pct = db.Column(
        db.Numeric(5, 2),
        nullable=False,
        default=0
    )

    tax_rate = db.Column(db.Integer, nullable=False)

    line_total = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint("qty >= 1", name="ck_txn_line_qty"),
        CheckConstraint(
            "line_discount_pct >= 0 AND line_discount_pct <= 100",
            name="ck_txn_line_discount"
        ),
        CheckConstraint(
            "tax_rate IN (5, 12, 18, 28)",
            name="ck_txn_line_tax_rate"
        ),
    )
    return_lines = db.relationship(
    "ReturnLine",
    back_populates="original_line",
    lazy=True
    )

    def __repr__(self):
        return f"<TxnLine {self.txn_id} - {self.line_no}>"
