"""SQLAlchemy models: one class for each table in the database."""
import datetime as dt
from decimal import Decimal

from sqlalchemy import (Boolean, CheckConstraint, Date, Index, Numeric, String,
                        TIMESTAMP, false, text)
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