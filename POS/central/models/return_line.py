
# import uuid
# from datetime import datetime
# from decimal import Decimal

# from sqlalchemy import (
#     CHAR,
#     CheckConstraint,
#     ForeignKey,
#     Integer,
#     Numeric,
#     DateTime,
# )
# from sqlalchemy.orm import Mapped, mapped_column, relationship

# from pos.central.models.base import Base


# class ReturnLine(Base):
#     __tablename__ = "return_line"

#     return_id: Mapped[str] = mapped_column(
#         CHAR(36),
#         primary_key=True,
#         default=lambda: str(uuid.uuid4())
#     )

#     original_txn_id: Mapped[str] = mapped_column(
#         CHAR(36),
#         ForeignKey("txn.txn_id"),
#         nullable=False
#     )

#     line_no: Mapped[int] = mapped_column(
#         Integer, nullable=False
#     )

#     qty_returned: Mapped[int] = mapped_column(
#         Integer, nullable=False
#     )

#     refund_amount: Mapped[Decimal] = mapped_column(
#         Numeric(12, 2), nullable=False
#     )

#     created_at: Mapped[datetime] = mapped_column(
#         DateTime, nullable=False
#     )

#     txn: Mapped["Txn"] = relationship(
#         back_populates="return_lines"
#     )

#     __table_args__ = (
#         CheckConstraint(
#             "qty_returned >= 1",
#             name="chk_return_line_qty"
#         ),
#     )



import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CHAR,
    CheckConstraint,
    ForeignKey,
    Integer,
    Numeric,
)
from sqlalchemy.dialects.mysql import TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pos.central.models.base import Base


class ReturnLine(Base):
    __tablename__ = "return_line"

    return_id: Mapped[str] = mapped_column(
        CHAR(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    original_txn_id: Mapped[str] = mapped_column(
        CHAR(36),
        ForeignKey("txn.txn_id"),
        nullable=False
    )

    line_no: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    qty_returned: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    refund_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2),
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(),
        nullable=False
    )

    txn: Mapped["Txn"] = relationship(
        back_populates="return_lines"
    )

    __table_args__ = (
        CheckConstraint(
            "qty_returned >= 1",
            name="chk_return_line_qty"
        ),
    )
