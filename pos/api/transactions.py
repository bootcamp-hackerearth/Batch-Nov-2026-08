
import uuid
from datetime import date
from decimal import Decimal
from uuid import UUID

from flask import Blueprint, request, jsonify

from pos.config import STORE_ID, TILL_ID
from pos.database.connection import SessionLocal
from pos.database.models import Txn, TxnLine, Tender, ApprovalRecord
from pos.domain.totals import calculate_transaction_totals
from pos.domain.manager_approval import verify_manager


transactions_bp = Blueprint("transactions", __name__)


@transactions_bp.route("/api/v1/transactions", methods=["POST"])
def create_transaction():

    # 1. Read request data
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Bad request body"}), 400

    txn_id = request.headers.get("Idempotency-Key")

    if not txn_id:
        return jsonify({"error": "Idempotency-Key is required"}), 400

    try:
        UUID(txn_id)
    except (ValueError, TypeError, AttributeError):
        return jsonify({"error": "Invalid transaction ID"}), 400

    if not isinstance(data.get("lines"), list):
        return jsonify({"error": "Lines must be a list"}), 400

    if not isinstance(data.get("tenders"), list):
        return jsonify({"error": "Tenders must be a list"}), 400

    if not data["lines"] or not data["tenders"]:
        return jsonify({"error": "Lines and tenders cannot be empty"}), 400

    # 2. Open database session
    db = SessionLocal()

    try:

        # 3. Check duplicate transaction
        existing_txn = db.get(Txn, txn_id)

        if existing_txn:
            return jsonify({
                "txn_id": existing_txn.txn_id,
                "grand_total": str(existing_txn.grand_total),
                "tax_total": str(existing_txn.tax_total)
            }), 200

        # 4. Prepare sale lines
        calculated_lines = []

        for line in data["lines"]:

            if not isinstance(line, dict):
                return jsonify({"error": "Invalid sale line"}), 400

            calculated_lines.append({
                "sku_id": line["sku_id"],
                "qty": int(line["qty"]),
                "unit_price": int(
                    Decimal(str(line["unit_price"])) * 100
                ),
                "line_discount_pct": Decimal(
                    str(line.get("line_discount_pct", 0))
                ),
                "tax_rate": Decimal(
                    str(line.get("tax_rate", 18))
                )
            })

        # 5. Calculate transaction totals
        totals = calculate_transaction_totals(calculated_lines)

        # 6. Check whether manager approval is required
        approval_required = any(
            line["line_discount_pct"] > Decimal("10")
            for line in calculated_lines
        )

        if (
            Decimal(totals["discount_total"]) * 100
            > Decimal(totals["subtotal"]) * 15
        ):
            approval_required = True

        manager_id = None
        reason_code = None

        if approval_required:

            manager_id = data.get("manager_id")
            manager_pin = data.get("manager_pin")
            reason_code = data.get("reason_code")

            allowed_reasons = [
                "price_match",
                "damaged",
                "loyalty_goodwill",
                "other"
            ]

            if reason_code not in allowed_reasons:
                return jsonify({
                    "error": "Valid approval reason is required"
                }), 403

            if not verify_manager(manager_id, manager_pin):
                return jsonify({
                    "error": "Discount needs approval"
                }), 403

        # 7. Validate tenders
        tender_total = 0
        tender_records = []

        for index, item in enumerate(data["tenders"], start=1):

            if not isinstance(item, dict):
                return jsonify({"error": "Invalid tender"}), 400

            amount = int(Decimal(str(item["amount"])) * 100)
            method = item["method"].lower()

            if amount <= 0:
                return jsonify({"error": "Tender amount must be positive"}), 400

            if method not in ["cash", "card", "upi", "gift_card"]:
                return jsonify({"error": "Invalid payment method"}), 400

            reference = item.get("reference")

            if method in ["card", "upi", "gift_card"] and not reference:
                return jsonify({"error": "Payment reference required"}), 400

            if method == "card" and str(reference).isdigit() and len(str(reference)) >= 13:
                return jsonify({"error": "Card number cannot be stored"}), 400

            tender_total += amount

            tender_records.append({
                "seq": index,
                "method": method,
                "amount": amount,
                "reference": reference
            })

        if tender_total != totals["grand_total"]:
            return jsonify({
                "error": "Tender sum does not equal grand_total"
            }), 422

        # 8. Create transaction record
        txn = Txn(
            txn_id=txn_id,
            store_id=STORE_ID,
            till_id=TILL_ID,
            cashier_id=data.get("cashier_id", "C001"),
            business_date=date.today(),
            status="completed",
            subtotal=Decimal(totals["subtotal"]) / 100,
            discount_total=Decimal(totals["discount_total"]) / 100,
            tax_total=Decimal(totals["tax_total"]) / 100,
            grand_total=Decimal(totals["grand_total"]) / 100,
            offline=False
        )

        db.add(txn)

        # 9. Save sale lines
        for line in totals["lines"]:

            original_line = calculated_lines[line["line_no"] - 1]

            sale_line = TxnLine(
                txn_id=txn_id,
                line_no=line["line_no"],
                sku_id=line["sku_id"],
                qty=original_line["qty"],
                unit_price=Decimal(original_line["unit_price"]) / 100,
                line_discount_pct=original_line["line_discount_pct"],
                tax_rate=int(original_line["tax_rate"]),
                line_total=Decimal(line["line_total"]) / 100
            )

            db.add(sale_line)

        # 10. Save tenders
        for item in tender_records:

            payment = Tender(
                txn_id=txn_id,
                seq=item["seq"],
                method=item["method"],
                amount=Decimal(item["amount"]) / 100,
                reference=item["reference"]
            )

            db.add(payment)

        # 11. Save manager approval if required
        if approval_required:

            approval = ApprovalRecord(
                id=str(uuid.uuid4()),
                txn_id=txn_id,
                action="discount_override",
                manager_id=manager_id,
                reason_code=reason_code
            )

            db.add(approval)

        # 12. Save everything in one database transaction
        db.commit()

        return jsonify({
            "txn_id": txn_id,
            "grand_total": str(txn.grand_total),
            "tax_total": str(txn.tax_total)
        }), 201

    except (ValueError, KeyError, TypeError, ArithmeticError) as error:

        db.rollback()

        return jsonify({"error": str(error)}), 400

    except Exception:

        db.rollback()

        return jsonify({"error": "Unable to save transaction"}), 500

    finally:
        db.close()
