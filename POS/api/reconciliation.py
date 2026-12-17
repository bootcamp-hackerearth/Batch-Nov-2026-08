
from datetime import date
from decimal import Decimal

from flask import Blueprint, jsonify, request
from sqlalchemy import select, distinct
from sqlalchemy.exc import SQLAlchemyError

from pos.central.database import SessionLocal
from pos.central.models import Txn, Tender, ReturnLine


reconciliation_bp = Blueprint(
    "reconciliation",
    __name__,
    url_prefix="/api/v1"
)


@reconciliation_bp.route("/reconciliation", methods=["GET"])
def get_reconciliation():

    store_id = request.args.get("store_id")
    till_id = request.args.get("till_id")
    business_date = request.args.get("date")

    # Check required query parameters
    if not store_id or not till_id or not business_date:
        return jsonify({
            "error": "store_id, till_id and date are required"
        }), 400

    # Validate date format
    try:
        business_date = date.fromisoformat(business_date)
    except ValueError:
        return jsonify({
            "error": "Invalid date format. Use YYYY-MM-DD"
        }), 400

    db = SessionLocal()

    try:
        # Check whether store exists
        store_exists = db.scalar(
            select(Txn.txn_id).where(
                Txn.store_id == store_id
            ).limit(1)
        )

        if not store_exists:
            return jsonify({
                "error": "Unknown store"
            }), 404

        # Check whether till exists for this store
        till_exists = db.scalar(
            select(Txn.txn_id).where(
                Txn.store_id == store_id,
                Txn.till_id == till_id
            ).limit(1)
        )

        if not till_exists:
            return jsonify({
                "error": "Unknown till"
            }), 404

        # Fetch completed transactions for this store, till and date
        transactions = db.scalars(
            select(Txn).where(
                Txn.store_id == store_id,
                Txn.till_id == till_id,
                Txn.business_date == business_date,
                Txn.status == "completed"
            )
        ).all()

        # Calculate reconciliation
        total_sales = sum(
            (txn.grand_total for txn in transactions),
            Decimal("0.00")
        )

        transaction_ids = [txn.txn_id for txn in transactions]

        total_refunds = Decimal("0.00")
        total_tenders = Decimal("0.00")
        total_change = Decimal("0.00")

        if transaction_ids:

            refunds = db.scalars(
                select(ReturnLine).where(
                    ReturnLine.original_txn_id.in_(transaction_ids),
                    ReturnLine.created_at >= business_date,
                    ReturnLine.created_at < date.fromordinal(
                        business_date.toordinal() + 1
                    )
                )
            ).all()

            total_refunds = sum(
                (item.refund_amount for item in refunds),
                Decimal("0.00")
            )

            tenders = db.scalars(
                select(Tender).where(
                    Tender.txn_id.in_(transaction_ids)
                )
            ).all()

            total_tenders = sum(
                (item.amount for item in tenders),
                Decimal("0.00")
            )

            # Calculate change for each transaction
            for txn in transactions:
                txn_tenders = [
                    item for item in tenders
                    if item.txn_id == txn.txn_id
                ]

                non_cash = sum(
                    (
                        item.amount for item in txn_tenders
                        if item.method != "cash"
                    ),
                    Decimal("0.00")
                )

                cash_amount = sum(
                    (
                        item.amount for item in txn_tenders
                        if item.method == "cash"
                    ),
                    Decimal("0.00")
                )

                cash_due = max(
                    Decimal("0.00"),
                    txn.grand_total - non_cash
                )

                change = max(
                    Decimal("0.00"),
                    cash_amount - cash_due
                )

                total_change += change

        expected_sales = total_sales - total_refunds
        actual_collections = total_tenders - total_change
        difference = expected_sales - actual_collections

        exceptions = []

        if difference != Decimal("0.00"):
            exceptions.append({
                "store_id": store_id,
                "till_id": till_id,
                "date": business_date.isoformat(),
                "expected_sales": str(expected_sales),
                "actual_collections": str(actual_collections),
                "difference": str(difference)
            })

        return jsonify({
            "difference": str(difference),
            "exceptions": exceptions
        }), 200

    except SQLAlchemyError:
        db.rollback()
        return jsonify({
            "error": "Database operation failed"
        }), 500

    finally:
        db.close()
