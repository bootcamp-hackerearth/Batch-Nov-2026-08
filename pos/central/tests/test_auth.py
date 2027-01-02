from uuid import uuid4

import pytest
from werkzeug.security import generate_password_hash

from pos.central.extensions import db
from pos.central.models.user import User


LOGIN_URL = "/api/v1/auth/login"
ME_URL = "/api/v1/auth/me"
LOGOUT_URL = "/api/v1/auth/logout"
HEALTH_URL = "/api/v1/auth/health"


def create_user(
    app,
    username="testuser",
    password="test123",
    role="admin",
    is_active=True
):
    user_id = str(uuid4())

    with app.app_context():
        user = User(
            user_id=user_id,
            username=username,
            password_hash=generate_password_hash(password),
            role=role,
            cashier_id=None,
            is_active=is_active
        )

        db.session.add(user)
        db.session.commit()

    return user_id


def login(client, username="testuser", password="test123"):
    return client.post(
        LOGIN_URL,
        json={
            "username": username,
            "password": password
        }
    )


def test_auth_health(client):
    response = client.get(HEALTH_URL)

    assert response.status_code == 200
    assert response.json["success"] is True
    assert response.json["message"] == "Authentication API is running"


def test_login_success(app, client):
    user_id = create_user(app)

    response = login(client)

    assert response.status_code == 200
    assert response.json["success"] is True
    assert response.json["message"] == "Login successful"
    assert response.json["access_token"]

    assert response.json["user"]["user_id"] == user_id
    assert response.json["user"]["username"] == "testuser"
    assert response.json["user"]["role"] == "admin"


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"username": "testuser"},
        {"password": "test123"},
        {"username": None, "password": "test123"},
        {"username": "testuser", "password": None},
        {"username": 123, "password": "test123"},
        {"username": "testuser", "password": 123},
    ],
)
def test_login_missing_or_invalid_fields(client, payload):
    response = client.post(
        LOGIN_URL,
        json=payload
    )

    assert response.status_code == 400
    assert response.json["success"] is False


@pytest.mark.parametrize(
    "payload",
    [
        {"username": "", "password": "test123"},
        {"username": "testuser", "password": ""},
        {"username": "", "password": ""},
    ],
)
def test_login_empty_credentials(client, payload):
    response = client.post(
        LOGIN_URL,
        json=payload
    )

    assert response.status_code == 401
    assert response.json["success"] is False


def test_login_invalid_username(app, client):
    create_user(app)

    response = login(
        client,
        username="unknownuser"
    )

    assert response.status_code == 401
    assert response.json["success"] is False
    assert "Invalid username or password" in response.json["message"]


def test_login_invalid_password(app, client):
    create_user(app)

    response = login(
        client,
        password="wrongpassword"
    )

    assert response.status_code == 401
    assert response.json["success"] is False


def test_login_inactive_user(app, client):
    create_user(
        app,
        is_active=False
    )

    response = login(client)

    assert response.status_code == 401
    assert response.json["success"] is False
    assert "inactive" in response.json["message"]


def test_login_trims_username(app, client):
    create_user(app)

    response = login(
        client,
        username="  testuser  "
    )

    assert response.status_code == 200
    assert response.json["success"] is True


def test_current_user_without_token(client):
    response = client.get(ME_URL)

    assert response.status_code == 401


def test_current_user_with_valid_token(app, client):
    user_id = create_user(app)

    login_response = login(client)
    token = login_response.json["access_token"]

    response = client.get(
        ME_URL,
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json["success"] is True
    assert response.json["user"]["user_id"] == user_id
    assert response.json["user"]["username"] == "testuser"


def test_current_user_inactive_account(app, client):
    user_id = create_user(app)

    login_response = login(client)
    token = login_response.json["access_token"]

    with app.app_context():
        user = db.session.get(User, user_id)
        user.is_active = False
        db.session.commit()

    response = client.get(
        ME_URL,
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 401
    assert response.json["success"] is False
    assert "inactive" in response.json["message"]


def test_logout_without_token(client):
    response = client.post(LOGOUT_URL)

    assert response.status_code == 401


def test_logout_success(app, client):
    create_user(app)

    login_response = login(client)
    token = login_response.json["access_token"]

    response = client.post(
        LOGOUT_URL,
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json["success"] is True
    assert response.json["message"] == "Logout successful"
