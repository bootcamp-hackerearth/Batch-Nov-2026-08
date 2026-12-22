import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    CHAR,
    Boolean,
    CheckConstraint,
    Date,
    Numeric,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.mysql import TIMESTAMP
from pos.central.models.base import Base
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pos.central.models.approval_log import ApprovalLog
    from pos.central.models.return_line import ReturnLine
    from pos.central.models.tender import Tender
    from pos.central.models.txn_line import TxnLine

class Txn(Base):
    __tablename__ = "txn"

    txn_id: Mapped[str] = mapped_column(
        CHAR(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    store_id: Mapped[str] = mapped_column(String(50), nullable=False)
    till_id: Mapped[str] = mapped_column(String(50), nullable=False)
    cashier_id: Mapped[str] = mapped_column(String(50), nullable=False)

    business_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False)

    subtotal: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    discount_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    tax_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    grand_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    offline: Mapped[bool] = mapped_column(Boolean, nullable=False)
    synced_at: Mapped[datetime | None] = mapped_column(
        TIMESTAMP(), nullable=True)

    txn_lines: Mapped[list["TxnLine"]] = relationship(
        back_populates="txn"
    )

    tenders: Mapped[list["Tender"]] = relationship(
        back_populates="txn"
    )

    approval_logs: Mapped[list["ApprovalLog"]] = relationship(
    back_populates="txn"
)

    return_lines: Mapped[list["ReturnLine"]] = relationship(
    back_populates="txn"
)

    __table_args__ = (
        CheckConstraint(
            "status IN ('open', 'completed', 'voided', "
            "'partially_returned', 'returned')",
            name="chk_txn_status"
        ),
        CheckConstraint(
            "subtotal >= 0 AND discount_total >= 0 "
            "AND tax_total >= 0 AND grand_total >= 0",
            name="chk_txn_amounts"
        ),
    )