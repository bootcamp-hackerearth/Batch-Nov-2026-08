from flask import Blueprint, jsonify

from pos.central.extensions import db
from pos.central.models.txn import Txn
from pos.central.models.txn_line import TxnLine
from pos.central.models.tender import Tender
from pos.central.models.approval_log import ApprovalLog


dashboard_bp = Blueprint(
    "dashboard",
    __name__,
    url_prefix="/api/v1"
)


@dashboard_bp.get("/dashboard/summary")
def dashboard_summary():

    try:
        total_transactions = db.session.query(Txn).count()

        total_transaction_lines = db.session.query(TxnLine).count()

        total_tenders = db.session.query(Tender).count()

        total_approvals = db.session.query(ApprovalLog).count()

        return jsonify({
            "total_transactions": total_transactions,
            "total_transaction_lines": total_transaction_lines,
            "total_tenders": total_tenders,
            "total_approvals": total_approvals
        }), 200

    except Exception as error:
        return jsonify({
            "error": "Unable to load dashboard summary",
            "details": str(error)
        }), 500