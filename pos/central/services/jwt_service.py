
from pos.central.models.revoked_token import RevokedToken


def is_token_revoked(jwt_header, jwt_payload):
    jti = jwt_payload["jti"]

    return RevokedToken.query.filter_by(
        jti=jti
    ).first() is not None
