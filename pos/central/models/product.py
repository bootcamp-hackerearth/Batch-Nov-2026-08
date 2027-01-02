
from sqlalchemy import CheckConstraint
from pos.central.extensions import db


class Product(db.Model):
    __tablename__ = "product"

    sku_id = db.Column(
        db.String(50),
        primary_key=True
    )

    product_name = db.Column(
        db.String(100),
        nullable=False
    )

    unit_price = db.Column(
        db.Numeric(10, 2),
        nullable=False
    )

    tax_rate = db.Column(
        db.Integer,
        nullable=False
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    __table_args__ = (
        CheckConstraint(
            "unit_price > 0",
            name="ck_product_price"
        ),
        CheckConstraint(
            "tax_rate IN (5, 12, 18, 28)",
            name="ck_product_tax_rate"
        ),
    )

    def __repr__(self):
        return f"<Product {self.sku_id} - {self.product_name}>"
