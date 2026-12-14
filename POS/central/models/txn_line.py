from decimal import Decimal

# from pos.central.models.txn import Txn
from sqlalchemy import (
    CHAR,
    CheckConstraint,
    ForeignKey,
    Integer,
    Numeric,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pos.central.models.base import Base


class TxnLine(Base):
    __tablename__ = "txn_line"

    txn_id: Mapped[str] = mapped_column(
        CHAR(36),
        ForeignKey("txn.txn_id"),
        primary_key=True
    )

    line_no: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    sku_id: Mapped[str] = mapped_column(String(50), nullable=False)
    qty: Mapped[int] = mapped_column(Integer, nullable=False)

    unit_price: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False
    )

    line_discount_pct: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), nullable=False, default=0
    )

    tax_rate: Mapped[int] = mapped_column(Integer, nullable=False)

    line_total: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False
    )

    txn: Mapped["Txn"] = relationship(back_populates="txn_lines")

    __table_args__ = (
        CheckConstraint("line_no >= 1", name="chk_txn_line_no"),
        CheckConstraint("qty >= 1", name="chk_txn_line_qty"),
        CheckConstraint(
            "line_discount_pct BETWEEN 0 AND 100",
            name="chk_txn_line_discount"
        ),
        CheckConstraint(
            "tax_rate IN (5, 12, 18, 28)",
            name="chk_txn_line_tax"
        ),
        CheckConstraint(
            "unit_price >= 0 AND line_total >= 0",
            name="chk_txn_line_amounts"
        ),
    )