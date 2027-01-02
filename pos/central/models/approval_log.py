
from sqlalchemy import CheckConstraint, ForeignKey, func
from pos.central.extensions import db


class ApprovalLog(db.Model):
    __tablename__ = "approval_log"

    id = db.Column(db.String(36), primary_key=True)

    txn_id = db.Column(
        db.String(36),
        ForeignKey("txn.txn_id"),
        nullable=True
    )

    action = db.Column(db.String(50), nullable=False)

    manager_id = db.Column(db.String(50), nullable=False)

    reason_code = db.Column(db.String(100), nullable=False)

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=func.current_timestamp()
    )

    __table_args__ = (
        CheckConstraint(
            "action IN ('discount_override', "
            "'return_no_receipt', 'void')",
            name="ck_approval_action"
        ),
    )
    transaction = db.relationship(
    "Txn",
    back_populates="approval_logs"
    )

    def __repr__(self):
        return f"<ApprovalLog {self.id} - {self.action}>"
