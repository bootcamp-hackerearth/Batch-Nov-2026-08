
import uuid

from sqlalchemy import CheckConstraint, UniqueConstraint, func
from werkzeug.security import generate_password_hash, check_password_hash

from pos.central.extensions import db


class User(db.Model):
    __tablename__ = "user"

    user_id = db.Column(
        db.String(50),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    username = db.Column(
        db.String(100),
        nullable=False,
        unique=True
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.String(20),
        nullable=False
    )

    cashier_id = db.Column(
        db.String(50),
        nullable=True
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=func.current_timestamp()
    )

    __table_args__ = (
        CheckConstraint(
            "role IN ('admin', 'manager', 'cashier')",
            name="ck_user_role"
        ),
        UniqueConstraint(
            "cashier_id",
            name="uq_user_cashier_id"
        ),
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"<User {self.username} - {self.role}>"
