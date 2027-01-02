
from pos.central.models.user import User


def authenticate_user(username, password):
    if not username or not password:
        return None

    user = User.query.filter_by(
        username=username.strip()
    ).first()

    if user is None:
        return None

    if not user.is_active:
        return None

    if not user.check_password(password):
        return None

    return user
