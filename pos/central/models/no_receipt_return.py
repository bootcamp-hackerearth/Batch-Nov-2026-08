
from sqlalchemy import CheckConstraint, ForeignKey, func

from pos.central.extensions import db


class NoReceiptReturn(db.Model):
    __tablename__ = "no_receipt_return"

    return_id = db.Column(
        db.String(36),
        primary_key=True
    )

    line_no = db.Column(
        db.Integer,
        primary_key=True
    )

    mobile = db.Column(
        db.String(10),
        nullable=False,
        index=True
    )

    sku_id = db.Column(
        db.String(50),
        nullable=False
    )

    qty_returned = db.Column(
        db.Integer,
        nullable=False
    )

    refund_amount = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    store_id = db.Column(
        db.String(50),
        nullable=True
    )

    till_id = db.Column(
        db.String(50),
        nullable=True
    )

    business_date = db.Column(
        db.Date,
        nullable=False
    )

    # Employee who processed the return
    processed_by = db.Column(
        db.String(50),
        ForeignKey("user.user_id"),
        nullable=True,
        index=True
    )

    # Manager/Admin who approved the return
    approved_by = db.Column(
        db.String(50),
        ForeignKey("user.user_id"),
        nullable=True,
        index=True
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=func.current_timestamp()
    )

    __table_args__ = (
        CheckConstraint(
            "qty_returned >= 1",
            name="ck_no_receipt_qty"
        ),
        CheckConstraint(
            "refund_amount >= 0",
            name="ck_no_receipt_refund"
        ),
    )

    def __repr__(self):
        return f"<NoReceiptReturn {self.return_id} - {self.mobile}>"
