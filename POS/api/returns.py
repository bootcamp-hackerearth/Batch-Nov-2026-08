
from flask import Blueprint

returns_bp = Blueprint(
    "returns",
    __name__,
    url_prefix="/api/v1"
)

import uuid
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP

from flask import Blueprint, jsonify, request
from sqlalchemy import func

from pos.central.database import SessionLocal
from pos.central.models import Txn, TxnLine, ReturnLine


returns_bp = Blueprint(
    "returns",
    __name__,
    url_prefix="/api/v1"
)


@returns_bp.route(
    "/transactions/<txn_id>/returns",
    methods=["POST"]
)
def return_with_receipt(txn_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON body"}), 400

    lines = data.get("lines")

    if not isinstance(lines, list) or not lines:
        return jsonify({"error": "At least one return line is required"}), 400

    refund_tender = data.get("refund_tender")

    if not isinstance(refund_tender, dict):
        return jsonify({"error": "refund_tender is required"}), 400

    method = refund_tender.get("method")

    if method not in ("cash", "card", "upi", "gift_card"):
        return jsonify({"error": "Invalid refund tender method"}), 400

    db = SessionLocal()

    try:
        txn = db.get(Txn, txn_id)

        if txn is None:
            return jsonify({"error": "Transaction not found"}), 404

        if txn.status not in ("completed", "partially_returned"):
            return jsonify({"error": "Transaction cannot be returned"}), 422

        today = date.today()

        if (today - txn.business_date).days > 30:
            return jsonify({
                "error": "Return period of 30 days has expired"
            }), 422

        return_id = str(uuid.uuid4())
        total_refund = Decimal("0.00")
        created_at = datetime.now()

        for item in lines:

            if not isinstance(item, dict):
                return jsonify({"error": "Invalid return line"}), 400

            line_no = item.get("line_no")
            qty = item.get("qty")

            if (
                isinstance(line_no, bool)
                or not isinstance(line_no, int)
                or line_no < 1
                or isinstance(qty, bool)
                or not isinstance(qty, int)
                or qty < 1
            ):
                return jsonify({"error": "Invalid line number or quantity"}), 400

            sale_line = db.get(
                TxnLine,
                (txn_id, line_no)
            )

            if sale_line is None:
                return jsonify({"error": "Sale line not found"}), 400

            already_returned = (
                db.query(func.coalesce(func.sum(ReturnLine.qty_returned), 0))
                .filter(
                    ReturnLine.original_txn_id == txn_id,
                    ReturnLine.line_no == line_no
                )
                .scalar()
            )

            remaining_qty = sale_line.qty - already_returned

            if qty > remaining_qty:
                return jsonify({
                    "error": "Return quantity exceeds quantity sold"
                }), 422

            unit_price = Decimal(str(sale_line.unit_price))
            discount_pct = Decimal(str(sale_line.line_discount_pct))

            discounted_price = (
                unit_price * (Decimal("1") - discount_pct / Decimal("100"))
            )

            line_refund = (
                discounted_price * qty
            ).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

            total_refund += line_refund

            return_line = ReturnLine(
                return_id=return_id,
                original_txn_id=txn_id,
                line_no=line_no,
                qty_returned=qty,
                refund_amount=line_refund,
                created_at=created_at
            )

            db.add(return_line)

        db.flush()

        all_lines = db.query(TxnLine).filter(
            TxnLine.txn_id == txn_id
        ).all()

        fully_returned = True

        for sale_line in all_lines:

            returned_qty = (
                db.query(func.coalesce(func.sum(ReturnLine.qty_returned), 0))
                .filter(
                    ReturnLine.original_txn_id == txn_id,
                    ReturnLine.line_no == sale_line.line_no
                )
                .scalar()
            )

            if returned_qty < sale_line.qty:
                fully_returned = False
                break

        txn.status = "returned" if fully_returned else "partially_returned"

        db.commit()

        return jsonify({
            "return_id": return_id,
            "refund_amount": str(total_refund),
        }), 201

    except Exception:
        db.rollback()
        return jsonify({"error": "Return could not be processed"}), 500

    finally:
        db.close()
