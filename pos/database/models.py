
import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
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
