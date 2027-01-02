
from datetime import date
from decimal import Decimal

from flask import Blueprint, jsonify, request

from pos.central.extensions import db
from pos.central.models import (
    Txn,
    Tender,
    ReturnLine,
    NoReceiptReturn,
)


reconciliation_bp = Blueprint(
    "reconciliation",
    __name__,
    url_prefix="/api/v1"
)


@reconciliation_bp.get("/reconciliation")
def get_reconciliation():

    store_id = request.args.get("store_id")
    till_id = request.args.get("till_id")
    date_value = request.args.get("date")

    # Validate query parameters.
    if not store_id or not till_id or not date_value:
        return jsonify({
            "error": "store_id, till_id and date are required"
        }), 400

    try:
        business_date = date.fromisoformat(date_value)
    except ValueError:
        return jsonify({
            "error": "Invalid date. Use YYYY-MM-DD format"
        }), 400

    # Check whether this store and till combination is known.
    known_transaction = Txn.query.filter_by(
        store_id=store_id,
        till_id=till_id
    ).first()

    known_no_receipt_return = NoReceiptReturn.query.filter_by(
        store_id=store_id,
        till_id=till_id
    ).first()

    if not known_transaction and not known_no_receipt_return:
        return jsonify({
            "error": "Unknown store or till"
        }), 404

    # Get completed sales, including transactions with returns.
    transactions = Txn.query.filter(
        Txn.store_id == store_id,
        Txn.till_id == till_id,
        Txn.business_date == business_date,
        Txn.status.in_([
            "completed",
            "partially_returned",
            "returned"
        ])
    ).all()

    transaction_ids = [
        transaction.txn_id
        for transaction in transactions
    ]

    sales_total = sum(
        (Decimal(str(txn.grand_total)) for txn in transactions),
        Decimal("0.00")
    )

    # Calculate tender total.
    tender_total = Decimal("0.00")

    if transaction_ids:
        tenders = Tender.query.filter(
            Tender.txn_id.in_(transaction_ids)
        ).all()

        tender_total = sum(
            (Decimal(str(tender.amount)) for tender in tenders),
            Decimal("0.00")
        )

    # Calculate receipt-based refunds.
    receipt_refund_total = Decimal("0.00")

    if transaction_ids:
        receipt_returns = ReturnLine.query.filter(
            ReturnLine.original_txn_id.in_(transaction_ids)
        ).all()

        receipt_refund_total = sum(
            (
                Decimal(str(item.refund_amount))
                for item in receipt_returns
            ),
            Decimal("0.00")
        )

    # Calculate no-receipt refunds for this till and date.
    no_receipt_returns = NoReceiptReturn.query.filter_by(
        store_id=store_id,
        till_id=till_id,
        business_date=business_date
    ).all()

    no_receipt_refund_total = sum(
        (
            Decimal(str(item.refund_amount))
            for item in no_receipt_returns
        ),
        Decimal("0.00")
    )

    refund_total = (
        receipt_refund_total + no_receipt_refund_total
    )

    # Central Txn model does not currently store change_given.
    change_given = Decimal("0.00")

    net_sales = sales_total - refund_total

    net_tenders = (
        tender_total - change_given - refund_total
    )

    difference = net_sales - net_tenders

    return jsonify({
        "store_id": store_id,
        "till_id": till_id,
        "business_date": business_date.isoformat(),
        "transaction_count": len(transactions),
        "sales_total": str(sales_total),
        "receipt_refund_total": str(receipt_refund_total),
        "no_receipt_refund_total": str(no_receipt_refund_total),
        "refund_total": str(refund_total),
        "tender_total": str(tender_total),
        "change_given": str(change_given),
        "net_sales": str(net_sales),
        "net_tenders": str(net_tenders),
        "difference": str(difference),
        "balanced": difference == Decimal("0.00")
    }), 200
