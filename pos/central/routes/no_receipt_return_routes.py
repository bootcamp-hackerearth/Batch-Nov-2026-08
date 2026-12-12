
import hmac

from flask import Blueprint, current_app, jsonify, request
from pos.central.extensions import db

from pos.central.services.transaction_service import (
    TransactionValidationError,
    NoReceiptReturnLimitError,
    NoReceiptReturnApprovalError,
    create_no_receipt_return,
)


no_receipt_return_bp = Blueprint(
    "no_receipt_returns",
    __name__,
    url_prefix="/api/v1/returns"
)


@no_receipt_return_bp.post("/no-receipt")
def process_no_receipt_return():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be a JSON object"
        }), 400

    manager_approval = None

    manager_id = data.get("manager_id")
    manager_pin = data.get("manager_pin")

    # If manager details are supplied, validate them.
    if manager_id is not None or manager_pin is not None:

        configured_pin = current_app.config.get("MANAGER_PIN")

        if not configured_pin:
            return jsonify({
                "error": "Manager PIN is not configured"
            }), 403

        if (
            not isinstance(manager_id, str)
            or not manager_id.strip()
            or not isinstance(manager_pin, str)
            or not hmac.compare_digest(
                manager_pin,
                configured_pin
            )
        ):
            return jsonify({
                "error": "Invalid manager approval"
            }), 403

        manager_approval = {
            "manager_id": manager_id.strip()
        }

    try:
        result = create_no_receipt_return(
            data,
            manager_approval
        )

    except NoReceiptReturnLimitError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 403

    except NoReceiptReturnApprovalError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 403

    except TransactionValidationError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        db.session.rollback()
        current_app.logger.exception(
            "Failed to process no-receipt return"
        )
        return jsonify({
            "error": "Unable to process no-receipt return"
        }), 500

    return jsonify(result), 201
