
from flask import Blueprint, request, jsonify

from flask_jwt_extended import (
    create_access_token,
    get_jwt,
    get_jwt_identity,
    jwt_required
)

from pos.central.extensions import db
from pos.central.models.user import User
from pos.central.models.revoked_token import RevokedToken
from pos.central.services.auth_service import authenticate_user


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/api/v1/auth"
)


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}

    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({
            "success": False,
            "message": "Username and password are required"
        }), 400

    user = authenticate_user(username, password)

    if user is None:
        return jsonify({
            "success": False,
            "message": "Invalid username or password, or account inactive"
        }), 401

    access_token = create_access_token(
        identity=user.user_id,
        additional_claims={
            "username": user.username,
            "role": user.role
        }
    )

    return jsonify({
        "success": True,
        "message": "Login successful",
        "access_token": access_token,
        "user": {
            "user_id": user.user_id,
            "username": user.username,
            "role": user.role
        }
    }), 200


@auth_bp.get("/me")
@jwt_required()
def current_user():
    user_id = get_jwt_identity()

    user = db.session.get(User, user_id)

    if user is None or not user.is_active:
        return jsonify({
            "success": False,
            "message": "User account not found or inactive"
        }), 401

    return jsonify({
        "success": True,
        "user": {
            "user_id": user.user_id,
            "username": user.username,
            "role": user.role
        }
    }), 200


@auth_bp.post("/logout")
@jwt_required()
def logout():
    token_data = get_jwt()

    revoked_token = RevokedToken(
        jti=token_data["jti"]
    )

    try:
        db.session.add(revoked_token)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": "Unable to complete logout"
        }), 500

    return jsonify({
        "success": True,
        "message": "Logout successful"
    }), 200


@auth_bp.get("/health")
def auth_health():
    return jsonify({
        "success": True,
        "message": "Authentication API is running"
    }), 200
