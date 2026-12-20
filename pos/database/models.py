
import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    Uuid,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Txn(Base):
    __tablename__ = "txn"

    __table_args__ = (
        CheckConstraint(
            "status IN ('open', 'completed', 'voided', "
            "'partially_returned', 'returned')",
            name="ck_txn_status",
        ),
    )

    txn_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False),
        primary_key=True,
        default=lambda: uuid.uuid4().hex,
    )

    store_id: Mapped[str] = mapped_column(Text, nullable=False)
    till_id: Mapped[str] = mapped_column(Text, nullable=False)
    cashier_id: Mapped[str] = mapped_column(Text, nullable=False)

    business_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False)

    subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    discount_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    tax_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    grand_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    offline: Mapped[bool] = mapped_column(Boolean, nullable=False)
    synced_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True,
    )


class TxnLine(Base):
    __tablename__ = "txn_line"

    __table_args__ = (
        CheckConstraint("qty >= 1", name="ck_txn_line_qty"),
        CheckConstraint(
            "line_discount_pct BETWEEN 0 AND 100",
            name="ck_txn_line_discount",
        ),
        CheckConstraint(
            "tax_rate IN (5, 12, 18, 28)",
            name="ck_txn_line_tax_rate",
        ),
    )

    txn_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("txn.txn_id"),
        primary_key=True,
    )

    line_no: Mapped[int] = mapped_column(Integer, primary_key=True)
    sku_id: Mapped[str] = mapped_column(Text, nullable=False)
    qty: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    line_discount_pct: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), nullable=False
    )
    tax_rate: Mapped[int] = mapped_column(Integer, nullable=False)
    line_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)


class Tender(Base):
    __tablename__ = "tender"

    __table_args__ = (
        CheckConstraint(
            "method IN ('cash', 'card', 'upi', 'gift_card')",
            name="ck_tender_method",
        ),
    )

    txn_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("txn.txn_id"),
        primary_key=True,
    )

    seq: Mapped[int] = mapped_column(Integer, primary_key=True)
    method: Mapped[str] = mapped_column(String(20), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    reference: Mapped[str | None] = mapped_column(Text, nullable=True)


class ApprovalRecord(Base):
    __tablename__ = "approval_log"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    txn_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("txn.txn_id"),
        nullable=False,
    )
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    manager_id: Mapped[str] = mapped_column(String(50), nullable=False)
    reason_code: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.now,
    )


class ReturnLine(Base):
    __tablename__ = "return_line"

    __table_args__ = (
        CheckConstraint(
            "qty_returned >= 1",
            name="ck_return_line_qty",
        ),
        CheckConstraint(
            "refund_amount >= 0",
            name="ck_return_line_refund",
        ),
    )

    return_id: Mapped[str] = mapped_column(
        String(50),
        primary_key=True,
    )

    line_no: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    original_txn_id: Mapped[str] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("txn.txn_id"),
        nullable=False,
    )

    qty_returned: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    refund_amount: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.now,
    )


class ReturnRecord(Base):
    __tablename__ = "return_record"

    return_id: Mapped[str] = mapped_column(
        String(50),
        primary_key=True,
    )

    original_txn_id: Mapped[str | None] = mapped_column(
        Uuid(as_uuid=False),
        ForeignKey("txn.txn_id"),
        nullable=True,
    )

    mobile: Mapped[str | None] = mapped_column(
        String(15),
        nullable=True,
    )

    line_no: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    sku_id: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    qty_returned: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    refund_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False,
    )

    refund_tender: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.now,
    )
