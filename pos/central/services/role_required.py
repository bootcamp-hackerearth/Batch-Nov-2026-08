
from functools import wraps

from flask import g, jsonify
from flask_jwt_extended import (
    verify_jwt_in_request,
    get_jwt_identity
)

from pos.central.extensions import db
from pos.central.models.user import User


def role_required(*allowed_roles):
    """
    Restrict an API endpoint to authenticated users
    with one of the specified roles.
    """

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            # Verify JWT access token
            verify_jwt_in_request()

            # Get authenticated user ID from JWT
            user_id = get_jwt_identity()

            # Retrieve user from database
            user = db.session.get(User, user_id)

            # Check whether the account exists and is active
            if user is None or not user.is_active:
                return jsonify({
                    "success": False,
                    "message": "User account not found or inactive"
                }), 401

            # Validate user role
            if user.role not in allowed_roles:
                return jsonify({
                    "success": False,
                    "message": "You do not have permission to access this resource"
                }), 403

            # Cashier accounts must have a cashier ID
            if user.role == "cashier" and not user.cashier_id:
                return jsonify({
                    "success": False,
                    "message": "Cashier ID is not configured for this account"
                }), 403

            # Store authenticated user for the route
            g.current_user = user

            return func(*args, **kwargs)

        return wrapper

    return decorator
