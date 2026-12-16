"""SQLAlchemy models: one class for each table in the database."""
import datetime as dt
from decimal import Decimal
from sqlalchemy import (Boolean, CheckConstraint, Date, ForeignKey, ForeignKeyConstraint,
                        Index, Integer, Numeric, String, TIMESTAMP, false, text)
from sqlalchemy.orm import Mapped, mapped_column

from pos.database import db


class Txn(db.Model):
    """Transaction header (table: txn)."""

    __tablename__ = "txn"

    txn_id: Mapped[str] = mapped_column(String(36), primary_key=True)   # UUID from the till
    store_id: Mapped[str] = mapped_column(String(20))
    till_id: Mapped[str] = mapped_column(String(20))
    cashier_id: Mapped[str] = mapped_column(String(50))
    business_date: Mapped[dt.date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20), server_default="open")
    subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), server_default=text("0.00"))
    discount_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), server_default=text("0.00"))
    tax_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), server_default=text("0.00"))
    grand_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), server_default=text("0.00"))
    offline: Mapped[bool] = mapped_column(Boolean, server_default=false())
    synced_at: Mapped[dt.datetime | None] = mapped_column(TIMESTAMP, nullable=True)

    __table_args__ = (
        CheckConstraint(
            "status IN ('open', 'completed', 'voided', 'partially_returned', 'returned')",
            name="chk_txn_status"),
        CheckConstraint(
            "subtotal >= 0 AND discount_total >= 0 AND tax_total >= 0 AND grand_total >= 0",
            name="chk_txn_amounts_not_negative"),
        CheckConstraint("grand_total = subtotal - discount_total",
                        name="chk_txn_grand_total"),
        Index("idx_txn_till_date", "store_id", "till_id", "business_date"),
    )

    def __repr__(self) -> str:
        return (f"Txn(txn_id={self.txn_id!r}, status={self.status!r}, "
                f"grand_total={self.grand_total})")

class TxnLine(db.Model):
    """One line of a sale (table: txn_line). The key is txn_id + line_no."""

    __tablename__ = "txn_line"

    txn_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("txn.txn_id", name="fk_txn_line_txn", ondelete="RESTRICT"),
        primary_key=True)
    line_no: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=False)
    sku_id: Mapped[str] = mapped_column(String(30))
    qty: Mapped[int] = mapped_column(Integer)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    line_discount_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), server_default=text("0.00"))
    tax_rate: Mapped[int] = mapped_column(Integer)
    line_total: Mapped[Decimal] = mapped_column(Numeric(12, 2))

    __table_args__ = (
        CheckConstraint("line_no >= 1", name="chk_txn_line_line_no"),
        CheckConstraint("qty >= 1", name="chk_txn_line_qty"),
        CheckConstraint("unit_price >= 0", name="chk_txn_line_price"),
        CheckConstraint("line_discount_pct BETWEEN 0 AND 100", name="chk_txn_line_discount"),
        CheckConstraint("tax_rate IN (5, 12, 18, 28)", name="chk_txn_line_tax_rate"),
        CheckConstraint("line_total >= 0 AND line_total <= qty * unit_price",
                        name="chk_txn_line_total"),
    )

    def __repr__(self) -> str:
        return (f"TxnLine(txn_id={self.txn_id!r}, line_no={self.line_no}, "
                f"sku_id={self.sku_id!r}, qty={self.qty})")


class Tender(db.Model):
    """One payment of a sale (table: tender). The key is txn_id + seq."""

    __tablename__ = "tender"

    txn_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("txn.txn_id", name="fk_tender_txn", ondelete="RESTRICT"),
        primary_key=True)
    seq: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=False)
    method: Mapped[str] = mapped_column(String(20))
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    reference: Mapped[str | None] = mapped_column(String(100), nullable=True)

    __table_args__ = (
        CheckConstraint("seq >= 1", name="chk_tender_seq"),
        CheckConstraint("method IN ('cash', 'card', 'upi', 'gift_card')", name="chk_tender_method"),
        CheckConstraint("amount > 0", name="chk_tender_amount"),
        CheckConstraint("method = 'cash' OR reference IS NOT NULL",
                        name="chk_tender_reference_needed"),
        CheckConstraint(
            "reference IS NULL OR reference NOT REGEXP '^([0-9][ -]?){13,16}$'",
            name="chk_tender_no_card_number"),
    )

    def __repr__(self) -> str:
        return (f"Tender(txn_id={self.txn_id!r}, seq={self.seq}, "
                f"method={self.method!r}, amount={self.amount})")

class ApprovalLog(db.Model):
    """A manager override or approval (table: approval_log)."""

    __tablename__ = "approval_log"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)        # UUID
    txn_id: Mapped[str | None] = mapped_column(
        String(36), ForeignKey("txn.txn_id", name="fk_approval_log_txn", ondelete="RESTRICT"),
        nullable=True)
    action: Mapped[str] = mapped_column(String(30))
    manager_id: Mapped[str] = mapped_column(String(50))
    reason_code: Mapped[str | None] = mapped_column(String(30), nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

    __table_args__ = (
        CheckConstraint("action IN ('discount_override', 'return_no_receipt', 'void')",
                        name="chk_approval_action"),
        CheckConstraint("action = 'return_no_receipt' OR txn_id IS NOT NULL",
                        name="chk_approval_txn_needed"),
        CheckConstraint(
            "action <> 'discount_override' OR (reason_code IS NOT NULL "
            "AND reason_code IN ('price_match', 'damaged', 'loyalty_goodwill', 'other'))",
            name="chk_approval_reason_code"),
        Index("idx_approval_action_date", "action", "created_at"),
    )

    def __repr__(self) -> str:
        return (f"ApprovalLog(action={self.action!r}, txn_id={self.txn_id!r}, "
                f"manager_id={self.manager_id!r})")


class ReturnLine(db.Model):
    """Quantity returned for one line of a sale (table: return_line)."""

    __tablename__ = "return_line"

    return_id: Mapped[str] = mapped_column(String(36), primary_key=True)    # UUID of the return
    line_no: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=False)
    original_txn_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    mobile: Mapped[str | None] = mapped_column(String(15), nullable=True)
    qty_returned: Mapped[int] = mapped_column(Integer)
    refund_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    created_at: Mapped[dt.datetime] = mapped_column(
        TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

    __table_args__ = (
        ForeignKeyConstraint(["original_txn_id", "line_no"],
                             ["txn_line.txn_id", "txn_line.line_no"],
                             name="fk_return_line_original_line", ondelete="RESTRICT"),
        CheckConstraint("line_no >= 1", name="chk_return_line_line_no"),
        CheckConstraint("qty_returned >= 1", name="chk_return_line_qty"),
        CheckConstraint("refund_amount >= 0", name="chk_return_line_refund"),
        CheckConstraint("original_txn_id IS NOT NULL OR mobile IS NOT NULL",
                        name="chk_return_line_origin"),
        Index("idx_return_line_mobile_date", "mobile", "created_at"),
    )

    def __repr__(self) -> str:
        return (f"ReturnLine(return_id={self.return_id!r}, line_no={self.line_no}, "
                f"qty_returned={self.qty_returned})")