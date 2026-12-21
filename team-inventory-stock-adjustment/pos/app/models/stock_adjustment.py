from datetime import datetime
from uuid import uuid4

from ..extensions import db


class StockAdjustment(db.Model):
    __tablename__ = "stock_adjustment"

    adjustment_id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    inventory_id = db.Column(
        db.String(36),
        db.ForeignKey("inventory.inventory_id"),
        nullable=False
    )

    adjustment_type = db.Column(
        db.String(10),
        nullable=False
    )

    quantity = db.Column(
        db.Integer,
        nullable=False
    )

    reason = db.Column(
        db.String(255),
        nullable=False
    )

    adjusted_by = db.Column(
        db.String(50),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    __table_args__ = (
        db.CheckConstraint(
            "adjustment_type IN ('IN', 'OUT')",
            name="ck_adjustment_type"
        ),
        db.CheckConstraint(
            "quantity > 0",
            name="ck_adjustment_positive_quantity"
        ),
    )

    inventory = db.relationship(
        "Inventory",
        back_populates="stock_adjustments"
    )

    def __repr__(self):
        return (
            f"<StockAdjustment {self.adjustment_id} "
            f"Type={self.adjustment_type} "
            f"Quantity={self.quantity}>"
        )