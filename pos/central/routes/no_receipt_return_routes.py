
import hmac

from flask import (
    Blueprint,
    current_app,
    jsonify,
    request,
    g,
)
from pos.central.models.no_receipt_return import NoReceiptReturn
from pos.central.models.user import User

from pos.central.extensions import db
from pos.central.services.role_required import role_required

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
@role_required("admin", "manager")
def process_no_receipt_return():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must be a JSON object"
        }), 400

    manager_approval = None

    manager_pin = data.get("manager_pin")

    # Validate manager approval when a PIN is supplied.
    if manager_pin is not None:

        configured_pin = current_app.config.get("MANAGER_PIN")

        if not configured_pin:
            return jsonify({
                "error": "Manager PIN is not configured"
            }), 403

        if (
            not isinstance(manager_pin, str)
            or not hmac.compare_digest(
                manager_pin,
                configured_pin
            )
        ):
            return jsonify({
                "error": "Invalid manager approval"
            }), 403

        # Record the authenticated user as the approver.
        manager_approval = {
            "manager_id": g.current_user.user_id
        }

    try:
        # Process the return and record the employee ID.
        result = create_no_receipt_return(
            data,
            manager_approval,
            processed_by=g.current_user.user_id
        )

    except NoReceiptReturnLimitError as error:
        db.session.rollback()
        return jsonify({
            "error": str(error)
        }), 403

    except NoReceiptReturnApprovalError as error:
        db.session.rollback()
        return jsonify({
            "error": str(error)
        }), 403

    except TransactionValidationError as error:
        db.session.rollback()
        return jsonify({
            "error": str(error)
        }), 400

    except Exception:
        db.session.rollback()
        current_app.logger.exception(
            "Failed to process no-receipt return"
        )
        return jsonify({
            "error": "Unable to process no-receipt return"
        }), 500

    return jsonify(result), 201
# ==================================================
# GET NO-RECEIPT RETURN DETAILS
# GET /api/v1/returns/no-receipt/<return_id>
# ==================================================

@no_receipt_return_bp.get("/no-receipt/<return_id>")
@role_required("admin", "manager", "cashier")
def get_no_receipt_return(return_id):

    try:
        # Fetch all rows belonging to this return
        return_rows = (
            NoReceiptReturn.query
            .filter_by(return_id=return_id)
            .order_by(NoReceiptReturn.line_no)
            .all()
        )

        if not return_rows:
            return jsonify({
                "error": "No-receipt return not found"
            }), 404

        # Restrict cashier access to their own returns
        if g.current_user.role == "cashier":

            if any(
                item.processed_by != g.current_user.user_id
                for item in return_rows
            ):
                return jsonify({
                    "error": "You are not authorized to view this return"
                }), 403

        first_item = return_rows[0]

        # Calculate total refund
        total_refund = sum(
            (item.refund_amount for item in return_rows),
            start=0
        )

        total_quantity = sum(
            item.qty_returned for item in return_rows
        )

        # Get employee username
        processed_user = User.query.filter_by(
            user_id=first_item.processed_by
        ).first()

        return jsonify({
            "return_id": return_id,
            "employee_name": (
                processed_user.username
                if processed_user else first_item.processed_by
            ),
            "processed_by": first_item.processed_by,
            "approved_by": first_item.approved_by,
            "mobile": first_item.mobile,
            "store_id": first_item.store_id,
            "till_id": first_item.till_id,
            "business_date": (
                first_item.business_date.isoformat()
            ),
            "status": "Returned",
            "refund_amount": str(total_refund),
            "total_quantity": total_quantity,

            "lines": [
                {
                    "line_no": item.line_no,
                    "sku_id": item.sku_id,
                    "qty_returned": item.qty_returned,
                    "refund_amount": str(item.refund_amount)
                }
                for item in return_rows
            ]
        }), 200

    except Exception:
        current_app.logger.exception(
            "Failed to retrieve no-receipt return details"
        )

        return jsonify({
            "error": "Unable to retrieve no-receipt return details"
        }), 500
