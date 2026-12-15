import os
from werkzeug.security import check_password_hash


def verify_manager(manager_id, manager_pin):
    saved_manager_id = os.getenv("POS_MANAGER_ID")
    saved_pin_hash = os.getenv("POS_MANAGER_PIN_HASH")

    if not saved_manager_id or not saved_pin_hash:
        return False

    if manager_id != saved_manager_id:
        return False

    return check_password_hash(saved_pin_hash, str(manager_pin))