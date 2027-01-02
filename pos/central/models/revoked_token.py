
from sqlalchemy import func
from pos.central.extensions import db


class RevokedToken(db.Model):
    __tablename__ = "revoked_token"

    id = db.Column(
        db.Integer,
        primary_key=True,
        autoincrement=True
    )

    jti = db.Column(
        db.String(36),
        nullable=False,
        unique=True
    )

    revoked_at = db.Column(
        db.DateTime,
        nullable=False,
        server_default=func.current_timestamp()
    )

    def __repr__(self):
        return f"<RevokedToken {self.jti}>"
