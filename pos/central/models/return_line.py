
from sqlalchemy import (
    CheckConstraint,
    ForeignKeyConstraint,
    func
)
from pos.central.extensions import db


class ReturnLine(db.Model):
    __tablename__ = "return_line"

    return_id = db.Column(
        db.String(36),
        primary_key=True
    )
    original_txn_id = db.Column(
        db.String(36),
        nullable=False
    )
    line_no = db.Column(
        db.Integer,
        primary_key=True
    )
    qty_returned = db.Column(
        db.Integer,
        nullable=False
    )
    refund_amount = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=func.current_timestamp()
    )

    __table_args__ = (
        ForeignKeyConstraint(
            ["original_txn_id", "line_no"],
            ["txn_line.txn_id", "txn_line.line_no"],
            name="fk_return_original_line"
        ),
        CheckConstraint(
            "qty_returned >= 1",
            name="ck_return_qty"
        ),
        CheckConstraint(
            "refund_amount >= 0",
            name="ck_return_refund"
        ),
    )
    original_line = db.relationship(
    "TxnLine",
    back_populates="return_lines"
    )

    def __repr__(self):
        return f"<ReturnLine {self.return_id} - {self.line_no}>"
