
import hmac
from uuid import UUID

from flask import Blueprint, current_app, jsonify, request
from sqlalchemy.exc import IntegrityError

from pos.central.extensions import db
from pos.central.models import Txn, ApprovalLog
from datetime import date
from uuid import uuid4

from pos.central.services.transaction_service import (
    TransactionValidationError,
    TenderMismatchError,
    validate_transaction_payload,
    calculate_transaction_totals,
    validate_tenders,
    save_transaction,
    ReturnValidationError,
   create_receipt_return,
)


transaction_bp = Blueprint(
    "transactions",
    __name__,
    url_prefix="/api/v1/transactions"
)


@transaction_bp.post("")
def create_transaction():

    # 1. Read idempotency key
    txn_id = request.headers.get("Idempotency-Key")

    if not txn_id:
        return jsonify({
            "error": "Idempotency-Key header is required"
        }), 400

    try:
        txn_id = str(UUID(txn_id))
    except (ValueError, TypeError, AttributeError):
        return jsonify({
            "error": "Idempotency-Key must be a valid UUID"
        }), 400

    # 2. Check duplicate transaction
    existing = db.session.get(Txn, txn_id)

    if existing:
        return jsonify({
            "txn_id": existing.txn_id,
            "message": "Duplicate transaction",
            "grand_total": str(existing.grand_total),
            "tax_total": str(existing.tax_total),
        }), 200

    # 3. Read request body
    data = request.get_json(silent=True)

    try:
        validate_transaction_payload(data)

        # Validate business date separately.
        from datetime import date

        date.fromisoformat(data["business_date"])

        # 4. Calculate totals
        totals = calculate_transaction_totals(
            data["lines"]
        )

        # 5. Validate tenders
        validate_tenders(
            data["tenders"],
            totals["grand_total"]
        )

    except TenderMismatchError as error:
        return jsonify({"error": str(error)}), 422

    except (TransactionValidationError, ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400

    # 6. Check manager approval
    manager_approval = None

    if totals["requires_manager_approval"]:

        approval = data.get("manager_approval")

        if not isinstance(approval, dict):
            return jsonify({
                "error": "Manager approval required"
            }), 403

        manager_id = approval.get("manager_id")
        manager_pin = approval.get("manager_pin")
        reason_code = approval.get("reason_code")

        configured_pin = current_app.config.get("MANAGER_PIN")

        if not configured_pin:
            return jsonify({
                "error": "Manager PIN is not configured"
            }), 403

        if (
            not isinstance(manager_id, str)
            or not manager_id.strip()
            or not isinstance(reason_code, str)
            or not reason_code.strip()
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
            "manager_id": manager_id,
            "reason_code": reason_code,
        }

    # 7. Save to MySQL
    try:
        transaction = save_transaction(
            txn_id,
            data,
            totals,
            manager_approval
        )

    except IntegrityError:
        current_app.logger.exception(
            "MySQL integrity error while saving transaction"
        )
        db.session.rollback()

        existing = db.session.get(Txn, txn_id)

        if existing:
            return jsonify({
                "txn_id": existing.txn_id,
                "message": "Duplicate transaction",
                "grand_total": str(existing.grand_total),
                "tax_total": str(existing.tax_total),
            }), 200

        return jsonify({
            "error": "Database constraint violation"
        }), 400
        
        

    except Exception:
        db.session.rollback()
        current_app.logger.exception(
            "Failed to save transaction"
        )
        return jsonify({
            "error": "Unable to save transaction"
        }), 500

    # 8. Return success
    return jsonify({
        "txn_id": transaction.txn_id,
        "grand_total": str(transaction.grand_total),
        "tax_total": str(transaction.tax_total),
    }), 201

@transaction_bp.post("/<txn_id>/returns")
def process_receipt_return(txn_id):
    try:
        txn_id = str(UUID(txn_id))
    except (ValueError, TypeError, AttributeError):
        return jsonify({"error": "Invalid transaction ID"}), 400

    data = request.get_json(silent=True)

    try:
        result = create_receipt_return(txn_id, data)

    except LookupError as error:
        return jsonify({"error": str(error)}), 404

    except ReturnValidationError as error:
        return jsonify({"error": str(error)}), 422

    except TransactionValidationError as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Failed to process receipt return")
        return jsonify({"error": "Unable to process return"}), 500

    return jsonify(result), 201

@transaction_bp.post("/<txn_id>/void")
def void_transaction(txn_id):

    # 1. Validate transaction ID.
    try:
        txn_id = str(UUID(txn_id))
    except (ValueError, TypeError, AttributeError):
        return jsonify({
            "error": "Invalid transaction ID"
        }), 400

    # 2. Find transaction.
    transaction = db.session.get(Txn, txn_id)

    if transaction is None:
        return jsonify({
            "error": "Transaction not found"
        }), 404

    # 3. Validate transaction status.
    if transaction.status != "completed":
        return jsonify({
            "error": "Only completed transactions can be voided"
        }), 422

    # 4. Validate same business day.
    today = date.today()

    if transaction.business_date != today:
        return jsonify({
            "error": "Transaction can only be voided on the same business day"
        }), 422

    # 5. Validate manager approval.
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Manager approval details are required"
        }), 403

    manager_id = data.get("manager_id")
    manager_pin = data.get("manager_pin")
    reason_code = data.get("reason_code")

    configured_pin = current_app.config.get("MANAGER_PIN")

    if not configured_pin:
        return jsonify({
            "error": "Manager PIN is not configured"
        }), 403

    if (
        not isinstance(manager_id, str)
        or not manager_id.strip()
        or not isinstance(reason_code, str)
        or not reason_code.strip()
        or not isinstance(manager_pin, str)
        or not hmac.compare_digest(
            manager_pin,
            configured_pin
        )
    ):
        return jsonify({
            "error": "Invalid manager approval"
        }), 403

    # 6. Update transaction status and record approval.
    try:
        transaction.status = "voided"

        approval = ApprovalLog(
            id=str(uuid4()),
            txn_id=txn_id,
            action="void",
            manager_id=manager_id,
            reason_code=reason_code
        )

        db.session.add(approval)
        db.session.commit()

    except Exception:
        db.session.rollback()
        current_app.logger.exception(
            "Failed to void transaction"
        )

        return jsonify({
            "error": "Unable to void transaction"
        }), 500

    # 7. Return success.
    return jsonify({
        "txn_id": txn_id,
        "status": "voided",
        "message": "Transaction voided successfully",
        "manager_id": manager_id,
        "reason_code": reason_code
    }), 200
