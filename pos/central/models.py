from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint
from typing import Any

db: Any=SQLAlchemy()

class TxnModel(db.Model):
    __tablename__="txn"
    __table_args__=(
        CheckConstraint(
            "status in ('open','completed','voided','returned','partially_returned')",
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
    notes=db.Column(db.String(200), nullable=True)  # small free text note on the bill

    # 1 bill -> many lines / tenders / returns
    lines=db.relationship("TxnLineModel", back_populates="txn", cascade="all, delete-orphan")
    tenders=db.relationship("TenderModel", back_populates="txn", cascade="all, delete-orphan")
    returns=db.relationship("ReturnLineModel", back_populates="txn")


class TxnLineModel(db.Model):
    __tablename__="txn_line"
    __table_args__=(
        CheckConstraint("qty>=1", name="check_line_qty"),
        CheckConstraint("line_discount_pct>=0 AND line_discount_pct<=100", name="check_line_discount"),
        CheckConstraint("tax_rate in (5,12,18,28)", name="check_tax_rate"),
    )

    txn_id=db.Column(db.String(36), db.ForeignKey("txn.txn_id"), primary_key=True)
    line_no=db.Column(db.Integer, primary_key=True)
    sku_id=db.Column(db.String(30), nullable=False)
    qty=db.Column(db.Integer, nullable=False)
    unit_price=db.Column(db.Numeric(10,2), nullable=False)
    line_discount_pct=db.Column(db.Numeric(5,2),nullable=False, default=0)
    tax_rate=db.Column(db.Integer, nullable=False)
    line_total=db.Column(db.Numeric(12,2), nullable=False)

    txn=db.relationship("TxnModel", back_populates="lines")


class TenderModel(db.Model):
    __tablename__="tender"
    __table_args__=(
        CheckConstraint("method in ('cash','card','upi','gift_card')", name="check_tender_method"),
    )

    txn_id=db.Column(db.String(36), db.ForeignKey("txn.txn_id"), primary_key=True)
    seq=db.Column(db.Integer, primary_key=True)
    method=db.Column(db.String(20), nullable=False)
    amount=db.Column(db.Numeric(12, 2), nullable=False)
    reference=db.Column(db.String(64), nullable=True)

    txn=db.relationship("TxnModel", back_populates="tenders")


class ApprovalLogModel(db.Model):
    __tablename__="approval_log"
    __table_args__=(
        CheckConstraint("action in ('discount_override','return_no_receipt','void')", name="check_ap"),
    )

    id=db.Column(db.String(36), primary_key=True)
    txn_id=db.Column(db.String(36), nullable=False)
    action=db.Column(db.String(30), nullable=False)
    manager_id=db.Column(db.String(30), nullable=False)
    reason_code=db.Column(db.String(50), nullable=False)
    created_at=db.Column(db.DateTime, nullable=False)


class ReturnLineModel(db.Model):
    __tablename__="return_line"
    __table_args__=(
        CheckConstraint("qty_returned>=1", name="check_return_qty"),
        CheckConstraint("refund_amount>=0",name="check_refund_amount"),
    )
    return_id=db.Column(db.String(36), primary_key=True)
    original_txn_id=db.Column(db.String(36), db.ForeignKey("txn.txn_id"), nullable=True)
    line_no=db.Column(db.Integer, nullable=False)
    qty_returned=db.Column(db.Integer, nullable=False)
    refund_amount=db.Column(db.Numeric(12, 2), nullable=False)
    mobile=db.Column(db.String(20), nullable=True)  # for daily no-receipt limit check
    created_at=db.Column(db.DateTime, nullable=False)

    txn=db.relationship("TxnModel", back_populates="returns", foreign_keys=[original_txn_id])
