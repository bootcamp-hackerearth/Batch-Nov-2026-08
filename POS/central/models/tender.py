from decimal import Decimal

# from pos.central.models.txn import Txn
from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    Numeric,
    CHAR,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pos.central.models.base import Base


class Tender(Base):
    __tablename__ = "tender"

    txn_id: Mapped[str] = mapped_column(
        CHAR(36),
        ForeignKey("txn.txn_id"),
        primary_key=True
    )

    seq: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    method: Mapped[str] = mapped_column(String(20), nullable=False)

    amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    reference: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    txn: Mapped["Txn"] = relationship(back_populates="tenders")

    __table_args__ = (
        CheckConstraint("seq >= 1", name="chk_tender_seq"),
        CheckConstraint(
            "method IN ('cash', 'card', 'upi', 'gift_card')",
            name="chk_tender_method"
        ),
        CheckConstraint("amount > 0", name="chk_tender_amount"),
    )