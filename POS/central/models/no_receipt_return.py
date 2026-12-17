
import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CHAR,
    CheckConstraint,
    Date,
    DateTime,
    Integer,
    Numeric,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from pos.central.models.base import Base


class NoReceiptReturn(Base):
    __tablename__ = "no_receipt_return"

    return_id: Mapped[str] = mapped_column(
        CHAR(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    line_no: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    mobile: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        index=True,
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

    store_id: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    till_id: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True,
    )

    business_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.current_timestamp(),
    )

    __table_args__ = (
        CheckConstraint(
            "qty_returned >= 1",
            name="ck_no_receipt_qty",
        ),
        CheckConstraint(
            "refund_amount >= 0",
            name="ck_no_receipt_refund",
        ),
    )
