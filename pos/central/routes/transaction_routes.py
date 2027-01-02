
import hmac
from datetime import date, datetime
from uuid import UUID, uuid4
from pos.central.models.user import User

from flask import (
    Blueprint,
    current_app,
    jsonify,
    request,
    g,
)
from pos.central.models.no_receipt_return import NoReceiptReturn

from sqlalchemy.exc import IntegrityError

from pos.central.extensions import db

from pos.central.models import (
    Txn,
    TxnLine,
    Tender,
    ApprovalLog,
)

from pos.central.services.role_required import role_required

from pos.central.services.transaction_service import (
    apply_catalogue_prices,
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


# ==================================================
# COMMON ROLE AND OWNERSHIP HELPERS
# ==================================================

def is_cashier():
    return g.current_user.role == "cashier"


def can_access_transaction(transaction):
    """
    Admin and Manager can access all transactions.
    Cashiers can access only their own transactions.
    """

    if not is_cashier():
        return True

    return transaction.cashier_id == g.current_user.cashier_id


def transaction_not_accessible():
    return jsonify({
        "error": "Transaction not found"
    }), 404


# ==================================================
# MANAGER APPROVAL VALIDATION
# ==================================================

def validate_manager_approval(data, totals):
    """Validate authenticated manager approval for discount overrides."""

    if not totals["requires_manager_approval"]:
        return None, None

    approval = data.get("manager_approval")

    if not isinstance(approval, dict):
        return None, (
            jsonify({"error": "Manager approval required"}),
            403
        )

    # A cashier cannot approve their own discount override.
    if g.current_user.role not in {"admin", "manager"}:
        return None, (
            jsonify({
                "error": "Only an Admin or Manager can approve this discount"
            }),
            403
        )

    manager_pin = approval.get("manager_pin")
    reason_code = approval.get("reason_code")

    configured_pin = current_app.config.get("MANAGER_PIN")

    if not configured_pin:
        return None, (
            jsonify({"error": "Manager PIN is not configured"}),
            403
        )

    if (
        not isinstance(reason_code, str)
        or not reason_code.strip()
        or not isinstance(manager_pin, str)
        or not hmac.compare_digest(manager_pin, configured_pin)
    ):
        return None, (
            jsonify({"error": "Invalid manager approval"}),
            403
        )

    # Use the authenticated user's ID instead of trusting request data.
    return {
        "manager_id": g.current_user.user_id,
        "reason_code": reason_code.strip(),
    }, None


# ==================================================
# TRANSACTION RESPONSE
# ==================================================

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
@role_required("admin", "manager", "cashier")
def create_transaction():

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

    existing = db.session.get(Txn, txn_id)

    if existing:
        if not can_access_transaction(existing):
            return transaction_not_accessible()

        return jsonify({
            "txn_id": existing.txn_id,
            "status": existing.status,
            "message": "Duplicate transaction",
            "grand_total": str(existing.grand_total),
            "tax_total": str(existing.tax_total),
        }), 200

    data = request.get_json(silent=True)

    try:
        if not isinstance(data, dict):
            raise TransactionValidationError(
                "Request body must be a JSON object"
            )

        # Cashier ID must come from the authenticated account.
        if is_cashier():
            data["cashier_id"] = g.current_user.cashier_id

        data["lines"] = apply_catalogue_prices(
            data.get("lines")
        )

        validate_transaction_payload(data)

        date.fromisoformat(data["business_date"])

        status = data.get("status", "completed")

        totals = calculate_transaction_totals(data["lines"])

        if status == "completed":
            validate_tenders(
                data["tenders"],
                totals["grand_total"]
            )

        manager_approval = None

        if status == "completed":
            manager_approval, error_response = (
                validate_manager_approval(data, totals)
            )

            if error_response:
                return error_response

    except TenderMismatchError as error:
        return jsonify({"error": str(error)}), 422

    except (TransactionValidationError, ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400

    try:
        transaction = save_transaction(
            txn_id,
            data,
            totals,
            manager_approval
        )

    except IntegrityError:
        db.session.rollback()

        existing = db.session.get(Txn, txn_id)

        if existing:
            if not can_access_transaction(existing):
                return transaction_not_accessible()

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
# LIST TRANSACTIONS
# GET /api/v1/transactions
# ==================================================


# ==================================================
# LIST TRANSACTIONS AND NO-RECEIPT RETURNS
# GET /api/v1/transactions
# ==================================================

@transaction_bp.get("")
@role_required("admin", "manager", "cashier")
def list_transactions():
    """Retrieve sales and no-receipt returns with pagination."""

    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 20))

        if page < 1 or per_page < 1:
            return jsonify({
                "error": "Page and per_page must be positive numbers"
            }), 400

        per_page = min(per_page, 100)

        # ------------------------------------------
        # 1. Fetch user information
        # ------------------------------------------

        users = User.query.all()

        users_by_id = {
            user.user_id: user
            for user in users
        }

        users_by_cashier_id = {
            user.cashier_id: user
            for user in users
            if user.cashier_id
        }

        # ------------------------------------------
        # 2. Fetch normal transactions
        # ------------------------------------------

        txn_query = Txn.query

        if is_cashier():
            txn_query = txn_query.filter_by(
                cashier_id=g.current_user.cashier_id
            )

        transactions = txn_query.all()

        history_records = []

        for txn in transactions:

            cashier_user = users_by_cashier_id.get(
                txn.cashier_id
            )

            employee_name = (
                cashier_user.username
                if cashier_user
                else txn.cashier_id
            )

            history_records.append({
                "type": "sale",
                "txn_id": txn.txn_id,
                "return_id": None,
                "store_id": txn.store_id,
                "till_id": txn.till_id,
                "cashier_id": txn.cashier_id,
                "employee_name": employee_name,
                "business_date": txn.business_date.isoformat(),
                "status": txn.status,
                "amount": str(txn.grand_total),
                "subtotal": str(txn.subtotal),
                "discount_total": str(txn.discount_total),
                "tax_total": str(txn.tax_total),
                "grand_total": str(txn.grand_total),
                "offline": txn.offline,
                "synced_at": (
                    txn.synced_at.isoformat()
                    if txn.synced_at else None
                ),
            })

        # ------------------------------------------
        # 3. Fetch no-receipt returns
        # ------------------------------------------

        return_query = NoReceiptReturn.query

        if is_cashier():
            return_query = return_query.filter_by(
                processed_by=g.current_user.user_id
            )

        return_rows = return_query.all()

        # ------------------------------------------
        # 4. Group return rows by return_id
        # ------------------------------------------

        grouped_returns = {}

        for item in return_rows:

            processed_user = users_by_id.get(
                item.processed_by
            )

            employee_name = (
                processed_user.username
                if processed_user
                else item.processed_by
            )

            if item.return_id not in grouped_returns:

                grouped_returns[item.return_id] = {
                    "type": "no_receipt_return",
                    "txn_id": None,
                    "return_id": item.return_id,
                    "store_id": item.store_id,
                    "till_id": item.till_id,
                    "cashier_id": (
                        processed_user.cashier_id
                        if processed_user
                        and processed_user.cashier_id
                        else item.processed_by
                    ),
                    "processed_by": item.processed_by,
                    "employee_name": employee_name,
                    "approved_by": item.approved_by,
                    "mobile": item.mobile,
                    "business_date": (
                        item.business_date.isoformat()
                    ),
                    "status": "Returned",
                    "amount": 0,
                    "refund_amount": 0,
                    "total_quantity": 0,
                    "offline": False,
                    "synced_at": None,
                }

            grouped_returns[item.return_id]["amount"] += (
                item.refund_amount
            )

            grouped_returns[item.return_id]["refund_amount"] += (
                item.refund_amount
            )

            grouped_returns[item.return_id]["total_quantity"] += (
                item.qty_returned
            )

        # ------------------------------------------
        # 5. Add grouped returns to history
        # ------------------------------------------

        for return_record in grouped_returns.values():

            return_record["amount"] = str(
                return_record["amount"]
            )

            return_record["refund_amount"] = str(
                return_record["refund_amount"]
            )

            history_records.append(return_record)

        # ------------------------------------------
        # 6. Sort combined history
        # ------------------------------------------

        history_records.sort(
            key=lambda record: (
                record["business_date"],
                record["txn_id"] or record["return_id"]
            ),
            reverse=True
        )

        # ------------------------------------------
        # 7. Apply pagination
        # ------------------------------------------

        total = len(history_records)

        start = (page - 1) * per_page
        end = start + per_page

        paginated_records = history_records[start:end]

        return jsonify({
            "transactions": paginated_records,
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "total_pages": (
                    (total + per_page - 1) // per_page
                ),
            }
        }), 200

    except ValueError:
        return jsonify({
            "error": "page and per_page must be valid integers"
        }), 400

    except Exception:
        current_app.logger.exception(
            "Failed to retrieve transaction history"
        )

        return jsonify({
            "error": "Unable to retrieve transaction history"
        }), 500

# ==================================================
# READ TRANSACTION
# GET /api/v1/transactions/<txn_id>
# ==================================================

@transaction_bp.get("/<txn_id>")
@role_required("admin", "manager", "cashier")
def get_transaction(txn_id):

    try:
        txn_id = str(UUID(txn_id))
    except (ValueError, TypeError, AttributeError):
        return jsonify({"error": "Invalid transaction ID"}), 400

    transaction = db.session.get(Txn, txn_id)

    if transaction is None or not can_access_transaction(transaction):
        return transaction_not_accessible()

    return jsonify(transaction_response(transaction)), 200


# ==================================================
# UPDATE TRANSACTION
# PUT/PATCH /api/v1/transactions/<txn_id>
# ==================================================

@transaction_bp.route("/<txn_id>", methods=["PUT", "PATCH"])
@role_required("admin", "manager", "cashier")
def update_transaction(txn_id):

    try:
        txn_id = str(UUID(txn_id))
    except (ValueError, TypeError, AttributeError):
        return jsonify({"error": "Invalid transaction ID"}), 400

    transaction = db.session.get(Txn, txn_id)

    if transaction is None or not can_access_transaction(transaction):
        return transaction_not_accessible()

    if transaction.status != "open":
        return jsonify({
            "error": "Only open transactions can be updated"
        }), 422

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "error": "Request body must be a non-empty JSON object"
        }), 400

    allowed_fields = {
        "lines",
        "tenders",
        "status",
        "manager_approval"
    }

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
        candidate["lines"] = apply_catalogue_prices(
            candidate["lines"]
        )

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

        db.session.query(TxnLine).filter_by(
            txn_id=txn_id
        ).delete(synchronize_session="fetch")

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

        db.session.query(Tender).filter_by(
            txn_id=txn_id
        ).delete(synchronize_session="fetch")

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
                None if transaction.offline
                else datetime.utcnow()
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

        return jsonify({
            "error": "Unable to update transaction"
        }), 500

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
@role_required("admin", "manager", "cashier")
def delete_transaction(txn_id):

    try:
        txn_id = str(UUID(txn_id))
    except (ValueError, TypeError, AttributeError):
        return jsonify({"error": "Invalid transaction ID"}), 400

    transaction = db.session.get(Txn, txn_id)

    if transaction is None or not can_access_transaction(transaction):
        return transaction_not_accessible()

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

        return jsonify({
            "error": "Unable to cancel transaction"
        }), 500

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
@role_required("admin", "manager", "cashier")
def process_receipt_return(txn_id):

    try:
        txn_id = str(UUID(txn_id))
    except (ValueError, TypeError, AttributeError):
        return jsonify({"error": "Invalid transaction ID"}), 400

    transaction = db.session.get(Txn, txn_id)

    if transaction is None or not can_access_transaction(transaction):
        return transaction_not_accessible()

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

        return jsonify({
            "error": "Unable to process return"
        }), 500

    return jsonify(result), 201


# ==================================================
# VOID TRANSACTION
# POST /api/v1/transactions/<txn_id>/void
# ==================================================

@transaction_bp.post("/<txn_id>/void")
@role_required("admin", "manager")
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

    manager_pin = data.get("manager_pin")
    reason_code = data.get("reason_code")
    configured_pin = current_app.config.get("MANAGER_PIN")

    if not configured_pin:
        return jsonify({
            "error": "Manager PIN is not configured"
        }), 403

    if (
        not isinstance(reason_code, str)
        or not reason_code.strip()
        or not isinstance(manager_pin, str)
        or not hmac.compare_digest(manager_pin, configured_pin)
    ):
        return jsonify({"error": "Invalid manager approval"}), 403

    # Use the authenticated Admin/Manager identity.
    manager_id = g.current_user.user_id

    try:
        transaction.status = "voided"

        db.session.add(
            ApprovalLog(
                id=str(uuid4()),
                txn_id=txn_id,
                action="void",
                manager_id=manager_id,
                reason_code=reason_code.strip(),
            )
        )

        db.session.commit()

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Failed to void transaction")

        return jsonify({
            "error": "Unable to void transaction"
        }), 500

    return jsonify({
        "txn_id": txn_id,
        "status": "voided",
        "message": "Transaction voided successfully",
        "manager_id": manager_id,
        "reason_code": reason_code.strip(),
    }), 200
