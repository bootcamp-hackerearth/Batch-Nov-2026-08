from datetime import datetime
from uuid import uuid4

from ..extensions import db


class Inventory(db.Model):
    __tablename__ = "inventory"

    inventory_id = db.Column(
        db.String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    store_id = db.Column(
        db.String(50),
        nullable=False
    )

    sku_id = db.Column(
        db.String(50),
        nullable=False
    )

    available_quantity = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    updated_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    __table_args__ = (
        db.UniqueConstraint(
            "store_id",
            "sku_id",
            name="uq_inventory_store_sku"
        ),
        db.CheckConstraint(
            "available_quantity >= 0",
            name="ck_inventory_non_negative"
        ),
    )

    stock_adjustments = db.relationship(
        "StockAdjustment",
        back_populates="inventory"
    )

    def __repr__(self):
        return (
            f"<Inventory {self.inventory_id} "
            f"Store={self.store_id} SKU={self.sku_id} "
            f"Quantity={self.available_quantity}>"
        )