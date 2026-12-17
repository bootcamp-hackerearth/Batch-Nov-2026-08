
from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash

from pos.config import MANAGER_ID, MANAGER_PIN_HASH
from pos.central.database import SessionLocal
from pos.central.services.no_receipt_return_service import (
    create_no_receipt_return,
    NoReceiptReturnValidationError,
    NoReceiptReturnLimitError,
    NoReceiptReturnApprovalError,
)

no_receipt_returns_bp = Blueprint(
    "no_receipt_returns",
    __name__,
    url_prefix="/api/v1/returns",
)


@no_receipt_returns_bp.post("/no-receipt")
def process_no_receipt_return():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    manager_id = data.get("manager_id")
    manager_pin = data.get("manager_pin")
    manager_approval = None

    # Validate manager credentials if supplied.
    if manager_id is not None or manager_pin is not None:
        if (
            not isinstance(manager_id, str)
            or not isinstance(manager_pin, str)
            or not MANAGER_ID
            or not MANAGER_PIN_HASH
            or manager_id.strip() != MANAGER_ID
            or not check_password_hash(MANAGER_PIN_HASH, manager_pin)
        ):
            return jsonify({"error": "Invalid manager approval"}), 403

        manager_approval = {"manager_id": manager_id.strip()}

    db = SessionLocal()

    try:
        result = create_no_receipt_return(
            db,
            data,
            manager_approval,
        )

        db.commit()
        return jsonify(result), 201

    except NoReceiptReturnApprovalError as error:
        db.rollback()
        return jsonify({"error": str(error)}), 403

    except NoReceiptReturnLimitError as error:
        db.rollback()
        return jsonify({"error": str(error)}), 403

    except NoReceiptReturnValidationError as error:
        db.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        db.rollback()
        return jsonify({"error": "Unable to process no-receipt return"}), 500

    finally:
        db.close()
