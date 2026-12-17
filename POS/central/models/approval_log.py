
import uuid
from datetime import datetime

from sqlalchemy import CHAR, CheckConstraint, ForeignKey, String
from sqlalchemy.dialects.mysql import TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column, relationship

from pos.central.models.base import Base


class ApprovalLog(Base):
    __tablename__ = "approval_log"

    id: Mapped[str] = mapped_column(
        CHAR(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    txn_id: Mapped[str | None] = mapped_column(
        CHAR(36),
        ForeignKey("txn.txn_id"),
        nullable=True
    )
    return_id: Mapped[str | None] = mapped_column(
    CHAR(36),
    nullable=True
    )

    action: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    manager_id: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    reason_code: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        TIMESTAMP(), nullable=False
    )

    txn: Mapped["Txn"] = relationship(
        back_populates="approval_logs"
    )

    __table_args__ = (
        CheckConstraint(
            "action IN ('discount_override', "
            "'return_no_receipt', 'void')",
            name="chk_approval_log_action"
        ),
    )
