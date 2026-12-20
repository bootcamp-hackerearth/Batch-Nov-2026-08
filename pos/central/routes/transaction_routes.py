
import hmac
from datetime import date
from uuid import UUID, uuid4

from flask import Blueprint, current_app, jsonify, request
from sqlalchemy.exc import IntegrityError

from pos.central.extensions import db
from pos.central.models import (
    Txn,
    TxnLine,
    Tender,
    ApprovalLog,
)
from pos.central.services.transaction_service import (
    TransactionValidationError,
    TenderMismatchError,
    ReturnValidationError,
    validate_transaction_payload,
    calculate_transaction_totals,
    validate_tenders,
    save_transaction,
    create_receipt_return,
)


transaction_bp = Blueprint(
    "transactions",
    __name__,
    url_prefix="/api/v1/transactions"
)


def validate_manager_approval(data, totals):
    """Validate manager approval when a discount override is required."""

    if not totals["requires_manager_approval"]:
        return None, None

    approval = data.get("manager_approval")

    if not isinstance(approval, dict):
        return None, (
            jsonify({"error": "Manager approval required"}),
            403
        )

    manager_id = approval.get("manager_id")
    manager_pin = approval.get("manager_pin")
    reason_code = approval.get("reason_code")

    configured_pin = current_app.config.get("MANAGER_PIN")

    if not configured_pin:
        return None, (
            jsonify({"error": "Manager PIN is not configured"}),
            403
        )

    if (
        not isinstance(manager_id, str)
        or not manager_id.strip()
        or not isinstance(reason_code, str)
        or not reason_code.strip()
        or not isinstance(manager_pin, str)
        or not hmac.compare_digest(manager_pin, configured_pin)
    ):
        return None, (
            jsonify({"error": "Invalid manager approval"}),
            403
        )

    return {
        "manager_id": manager_id,
        "reason_code": reason_code,
    }, None


def transaction_response(transaction):
    """Build a consistent transaction response."""

    return {
        "txn_id": transaction.txn_id,
        "store_id": transaction.store_id,
        "till_id": transaction.till_id,
        "cashier_id": transaction.cashier_id,
        "business_date": transaction.business_date.isoformat(),
        "status": transaction.status,
        "subtotal": str(transaction.subtotal),
        "discount_total": str(transaction.discount_total),
        "tax_total": str(transaction.tax_total),
        "grand_total": str(transaction.grand_total),
        "offline": transaction.offline,
        "synced_at": (
            transaction.synced_at.isoformat()
            if transaction.synced_at else None
        ),
        "lines": [
            {
                "line_no": line.line_no,
                "sku_id": line.sku_id,
                "qty": line.qty,
                "unit_price": str(line.unit_price),
                "line_discount_pct": str(line.line_discount_pct),
                "tax_rate": line.tax_rate,
                "line_total": str(line.line_total),
            }
            for line in transaction.lines
        ],
        "tenders": [
            {
                "seq": tender.seq,
                "method": tender.method,
                "amount": str(tender.amount),
                "reference": tender.reference,
            }
            for tender in db.session.query(Tender)
            .filter_by(txn_id=transaction.txn_id)
            .order_by(Tender.seq)
            .all()
        ],
    }


# ==================================================
# CREATE TRANSACTION
# POST /api/v1/transactions
# ==================================================

@transaction_bp.post("")
def create_transaction():
#Idempotency-Key validation
    txn_id = request.headers.get("Idempotency-Key")

    if not txn_id:
        return jsonify({
            "error": "Idempotency-Key header is required"
        }), 400
#UUID validation
    try:
        txn_id = str(UUID(txn_id))
    except (ValueError, TypeError, AttributeError):
        return jsonify({
            "error": "Idempotency-Key must be a valid UUID"
        }), 400

    existing = db.session.get(Txn, txn_id)
#Duplicate transaction check
    if existing:
        return jsonify({
            "txn_id": existing.txn_id,
            "status": existing.status,
            "message": "Duplicate transaction",
            "grand_total": str(existing.grand_total),
            "tax_total": str(existing.tax_total),
        }), 200
#Receive and validate transaction data
    data = request.get_json(silent=True)

    try:
        validate_transaction_payload(data)

        date.fromisoformat(data["business_date"])

        status = data.get("status", "completed")
#Calculate totals and validate payment
        totals = calculate_transaction_totals(data["lines"])

        if status == "completed":
            validate_tenders(
                data["tenders"],
                totals["grand_total"]
            )
#Manager approval
        manager_approval = None

        if status == "completed":
            manager_approval, error_response = (
                validate_manager_approval(data, totals)
            )

            if error_response:
                return error_response
#Handle validation errors
    except TenderMismatchError as error:
        return jsonify({"error": str(error)}), 422

    except (TransactionValidationError, ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400
#Save the transaction
    try:
        transaction = save_transaction(
            txn_id,
            data,
            totals,
            manager_approval
        )
#Database error handling
    except IntegrityError:
        db.session.rollback()

        existing = db.session.get(Txn, txn_id)

        if existing:
            return jsonify({
                "txn_id": existing.txn_id,
                "status": existing.status,
                "message": "Duplicate transaction",
            }), 200

        current_app.logger.exception("Transaction integrity error")
        return jsonify({
            "error": "Database constraint violation"
        }), 400

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Failed to save transaction")
        return jsonify({
            "error": "Unable to save transaction"
        }), 500

    return jsonify({
        "message": "Transaction created successfully",
        **transaction_response(transaction),
    }), 201


# ==================================================
# READ TRANSACTION
# GET /api/v1/transactions/<txn_id>
# ==================================================

@transaction_bp.get("/<txn_id>")
def get_transaction(txn_id):

    try:
        txn_id = str(UUID(txn_id))
    except (ValueError, TypeError, AttributeError):
        return jsonify({"error": "Invalid transaction ID"}), 400

    transaction = db.session.get(Txn, txn_id)

    if transaction is None:
        return jsonify({"error": "Transaction not found"}), 404

    return jsonify(transaction_response(transaction)), 200


# ==================================================
# UPDATE TRANSACTION
# PATCH /api/v1/transactions/<txn_id>
# ==================================================
@transaction_bp.route("/<txn_id>",methods=["PUT", "PATCH"])
def update_transaction(txn_id):

    try:
        txn_id = str(UUID(txn_id))
    except (ValueError, TypeError, AttributeError):
        return jsonify({"error": "Invalid transaction ID"}), 400

    transaction = db.session.get(Txn, txn_id)

    if transaction is None:
        return jsonify({"error": "Transaction not found"}), 404

    if transaction.status != "open":
        return jsonify({
            "error": "Only open transactions can be updated"
        }), 422

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "error": "Request body must be a non-empty JSON object"
        }), 400

    allowed_fields = {"lines", "tenders", "status", "manager_approval"}

    unknown_fields = set(data.keys()) - allowed_fields

    if unknown_fields:
        return jsonify({
            "error": "Unsupported fields",
            "fields": sorted(unknown_fields),
        }), 400

    new_status = data.get("status", "open")

    if new_status not in {"open", "completed"}:
        return jsonify({
            "error": "status must be open or completed"
        }), 400

    existing_lines = [
        {
            "line_no": line.line_no,
            "sku_id": line.sku_id,
            "qty": line.qty,
            "unit_price": str(line.unit_price),
            "line_discount_pct": str(line.line_discount_pct),
            "tax_rate": line.tax_rate,
        }
        for line in transaction.lines
    ]

    candidate = {
        "store_id": transaction.store_id,
        "till_id": transaction.till_id,
        "cashier_id": transaction.cashier_id,
        "business_date": transaction.business_date.isoformat(),
        "offline": transaction.offline,
        "status": new_status,
        "lines": data.get("lines", existing_lines),
        "tenders": data.get("tenders", []),
    }

    if "manager_approval" in data:
        candidate["manager_approval"] = data["manager_approval"]

    try:
        validate_transaction_payload(candidate)

        totals = calculate_transaction_totals(candidate["lines"])

        if new_status == "completed":
            validate_tenders(
                candidate["tenders"],
                totals["grand_total"]
            )

            manager_approval, error_response = (
                validate_manager_approval(candidate, totals)
            )

            if error_response:
                return error_response

        else:
            manager_approval = None

        # Replace old transaction lines.
        db.session.query(TxnLine).filter_by(
            txn_id=txn_id).delete(synchronize_session="fetch")

        db.session.flush()
       

        for line in totals["lines"]:
            db.session.add(
                TxnLine(
                    txn_id=txn_id,
                    line_no=line["line_no"],
                    sku_id=line["sku_id"],
                    qty=line["qty"],
                    unit_price=line["unit_price"],
                    line_discount_pct=line["line_discount_pct"],
                    tax_rate=line["tax_rate"],
                    line_total=line["line_total"],
                )
            )

        # Replace old tenders.
        db.session.query(Tender).filter_by(
            txn_id=txn_id).delete(synchronize_session="fetch")

        db.session.flush()

        for tender in candidate["tenders"]:
            db.session.add(
                Tender(
                    txn_id=txn_id,
                    seq=tender["seq"],
                    method=tender["method"],
                    amount=tender["amount"],
                    reference=tender.get("reference"),
                )
            )

        transaction.subtotal = totals["subtotal"]
        transaction.discount_total = totals["discount_total"]
        transaction.tax_total = totals["tax_total"]
        transaction.grand_total = totals["grand_total"]
        transaction.status = new_status

        if new_status == "completed":
            transaction.synced_at = (
                None if transaction.offline else __import__(
                    "datetime"
                ).datetime.utcnow()
            )

            if manager_approval:
                db.session.add(
                    ApprovalLog(
                        id=str(uuid4()),
                        txn_id=txn_id,
                        action="discount_override",
                        manager_id=manager_approval["manager_id"],
                        reason_code=manager_approval["reason_code"],
                    )
                )

        db.session.commit()

    except TenderMismatchError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 422

    except (TransactionValidationError, ValueError, TypeError) as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Failed to update transaction")
        return jsonify({"error": "Unable to update transaction"}), 500

    db.session.refresh(transaction)

    return jsonify({
        "message": "Transaction updated successfully",
        **transaction_response(transaction),
    }), 200


# ==================================================
# DELETE TRANSACTION
# DELETE /api/v1/transactions/<txn_id>
# ==================================================

@transaction_bp.delete("/<txn_id>")
def delete_transaction(txn_id):

    try:
        txn_id = str(UUID(txn_id))
    except (ValueError, TypeError, AttributeError):
        return jsonify({"error": "Invalid transaction ID"}), 400

    transaction = db.session.get(Txn, txn_id)

    if transaction is None:
        return jsonify({"error": "Transaction not found"}), 404

    if transaction.status != "open":
        return jsonify({
            "error": "Only open transactions can be cancelled"
        }), 422

    try:
        transaction.status = "cancelled"
        db.session.commit()

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Failed to cancel transaction")
        return jsonify({"error": "Unable to cancel transaction"}), 500

    return jsonify({
        "txn_id": txn_id,
        "status": "cancelled",
        "message": "Open transaction cancelled successfully",
    }), 200


# ==================================================
# RECEIPT RETURN
# POST /api/v1/transactions/<txn_id>/returns
# ==================================================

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


# ==================================================
# VOID TRANSACTION
# POST /api/v1/transactions/<txn_id>/void
# ==================================================

@transaction_bp.post("/<txn_id>/void")
def void_transaction(txn_id):

    try:
        txn_id = str(UUID(txn_id))
    except (ValueError, TypeError, AttributeError):
        return jsonify({"error": "Invalid transaction ID"}), 400

    transaction = db.session.get(Txn, txn_id)

    if transaction is None:
        return jsonify({"error": "Transaction not found"}), 404

    if transaction.status != "completed":
        return jsonify({
            "error": "Only completed transactions can be voided"
        }), 422

    if transaction.business_date != date.today():
        return jsonify({
            "error": "Transaction can only be voided on the same business day"
        }), 422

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
        or not hmac.compare_digest(manager_pin, configured_pin)
    ):
        return jsonify({"error": "Invalid manager approval"}), 403

    try:
        transaction.status = "voided"

        db.session.add(
            ApprovalLog(
                id=str(uuid4()),
                txn_id=txn_id,
                action="void",
                manager_id=manager_id,
                reason_code=reason_code,
            )
        )

        db.session.commit()

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Failed to void transaction")
        return jsonify({"error": "Unable to void transaction"}), 500

    return jsonify({
        "txn_id": txn_id,
        "status": "voided",
        "message": "Transaction voided successfully",
        "manager_id": manager_id,
        "reason_code": reason_code,
    }), 200
