import uuid
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from werkzeug.security import check_password_hash


from pos.config import (
    STORE_ID,
    TILL_ID,
    LINE_DISCOUNT_LIMIT_PCT,
    TOTAL_DISCOUNT_LIMIT_PCT,
    MANAGER_ID,
    MANAGER_PIN_HASH,
)

from pos.central.database import SessionLocal
from pos.central.models import Txn, TxnLine, Tender, ApprovalLog, tender


transactions_bp = Blueprint(
    "transactions",
    __name__,
    url_prefix="/api/v1"
)


# --------------------------------------------------
# 1. MONEY HELPER
# --------------------------------------------------

def money(value):
    return Decimal(str(value)).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP
    )


# --------------------------------------------------
# 2. TRANSACTION CALCULATION
# --------------------------------------------------

def calculate_transaction(lines):
    subtotal = Decimal("0.00")
    discount_total = Decimal("0.00")
    grand_total = Decimal("0.00")
    tax_total = Decimal("0.00")

    calculated_lines = []

    for line in lines:
        qty = line["qty"]
        unit_price = money(line["unit_price"])

        discount_pct = Decimal(
            str(line.get("line_discount_pct", 0))
        )

        tax_rate = Decimal(str(line["tax_rate"]))

        gross = money(qty * unit_price)

        discount = money(
            gross * discount_pct / Decimal("100")
        )

        line_total = money(gross - discount)

        tax_component = money(
            line_total * tax_rate /
            (Decimal("100") + tax_rate)
        )

        subtotal += gross
        discount_total += discount
        grand_total += line_total
        tax_total += tax_component

        calculated_lines.append({
            "sku_id": line["sku_id"],
            "qty": qty,
            "unit_price": unit_price,
            "line_discount_pct": discount_pct,
            "tax_rate": int(tax_rate),
            "line_total": line_total,
        })

    return {
        "subtotal": money(subtotal),
        "discount_total": money(discount_total),
        "grand_total": money(grand_total),
        "tax_total": money(tax_total),
        "lines": calculated_lines,
    }


# --------------------------------------------------
# 3. REQUEST VALIDATION
# --------------------------------------------------

def validate_request(data):

    if not isinstance(data, dict):
        return "Request body must be a JSON object."

    if not isinstance(data.get("cashier_id"), str) or not data["cashier_id"].strip():
        return "Valid cashier_id is required."

    lines = data.get("lines")
    tenders = data.get("tenders")

    if not isinstance(lines, list) or not lines:
        return "At least one transaction line is required."

    if not isinstance(tenders, list) or not tenders:
        return "At least one tender is required."

    for line in lines:
        if not isinstance(line, dict):
            return "Each line must be an object."

        required = ["sku_id", "qty", "unit_price", "tax_rate"]

        if any(field not in line for field in required):
            return "A line is missing required fields."

        if not isinstance(line["sku_id"], str) or not line["sku_id"].strip():
            return "sku_id must be a non-empty string."

        if type(line["qty"]) is not int or line["qty"] < 1:
            return "Quantity must be an integer greater than zero."

        try:
            price = Decimal(str(line["unit_price"]))
            discount = Decimal(str(line.get("line_discount_pct", 0)))
            tax = Decimal(str(line["tax_rate"]))
        except Exception:
            return "Invalid numeric value in transaction line."

        if not price.is_finite() or price < 0:
            return "Unit price must be a valid non-negative amount."

        if not discount.is_finite() or not 0 <= discount <= 100:
            return "Discount must be between 0 and 100."

        if discount.as_tuple().exponent < -2:
            return "Discount supports at most two decimal places."

        if not tax.is_finite() or tax not in (5, 12, 18, 28):
            return "Invalid tax rate."

    allowed_methods = {"cash", "card", "upi", "gift_card"}

    for tender in tenders:
        if not isinstance(tender, dict):
            return "Each tender must be an object."

        # if tender.get("method") not in allowed_methods:
        #     return "Invalid tender method."

        method = tender.get("method")

        if not isinstance(method, str) or method not in allowed_methods:
            return "Invalid tender method."
 
        if "amount" not in tender:
            return "Tender amount is required."

        try:
            amount = Decimal(str(tender["amount"]))
        except Exception:
            return "Invalid tender amount."

        if not amount.is_finite() or amount <= 0:
            return "Tender amount must be greater than zero."

        if money(amount) != amount:
            return "Tender amount supports at most two decimal places."

        reference = tender.get("reference")

        if reference is not None and not isinstance(reference, str):
            return "Tender reference must be a string."

    return None


# --------------------------------------------------
# 4. DISCOUNT APPROVAL
# --------------------------------------------------

def check_discount_approval(data, calculation):

    needs_approval = any(
        line["line_discount_pct"] >
        Decimal(str(LINE_DISCOUNT_LIMIT_PCT))
        for line in calculation["lines"]
    )

    total_limit = (
        calculation["subtotal"] *
        Decimal(str(TOTAL_DISCOUNT_LIMIT_PCT)) /
        Decimal("100")
    )

    if calculation["discount_total"] > total_limit:
        needs_approval = True

    if not needs_approval:
        return None

    approval = data.get("manager_approval")

    if not isinstance(approval, dict):
        return "Manager approval is required."

    manager_id = approval.get("manager_id")
    reason_code = approval.get("reason_code")

    valid_reasons = {
        "price_match",
        "damaged",
        "loyalty_goodwill",
        "other",
    }

    if not isinstance(manager_id, str) or not manager_id.strip():
        return "Valid manager_id is required."

    # if reason_code not in valid_reasons:
    #     return "Invalid manager approval reason code."
    if not isinstance(reason_code, str) or reason_code not in valid_reasons:
        return "Invalid manager approval reason code."

    return {
        "manager_id": manager_id,
        "reason_code": reason_code,
    }


# --------------------------------------------------
# 5. TENDER VALIDATION
# --------------------------------------------------

def validate_tenders(tenders, grand_total):

    total_tender = money(sum(
        (money(t["amount"]) for t in tenders),
        Decimal("0.00")
    ))

    if total_tender < grand_total:
        return None, "Tender short: payment is less than grand total."

    non_cash = money(sum(
        (
            money(t["amount"])
            for t in tenders
            if t["method"] != "cash"
        ),
        Decimal("0.00")
    ))

    cash_amount = money(sum(
        (
            money(t["amount"])
            for t in tenders
            if t["method"] == "cash"
        ),
        Decimal("0.00")
    ))

    cash_due = max(
        Decimal("0.00"),
        money(grand_total - non_cash)
    )

    change = max(
        Decimal("0.00"),
        money(cash_amount - cash_due)
    )

    if money(total_tender - change) != grand_total:
        return None, "Tender total does not match grand total."

    return change, None


# --------------------------------------------------
# 6. POST TRANSACTION ENDPOINT
# --------------------------------------------------

@transactions_bp.route("/transactions", methods=["POST"])
def create_transaction():

    data = request.get_json(silent=True)

    if data is None:
        return jsonify({
            "error": "Request must contain valid JSON."
        }), 400

    validation_error = validate_request(data)

    if validation_error:
        return jsonify({"error": validation_error}), 400

    txn_id = request.headers.get("Idempotency-Key")

    if not txn_id:
        return jsonify({
            "error": "Idempotency-Key header is required."
        }), 400

    try:
        txn_id = str(uuid.UUID(txn_id))
    except ValueError:
        return jsonify({
            "error": "Idempotency-Key must be a valid UUID."
        }), 400

    db = SessionLocal()

    try:

        # Check duplicate transaction first.
        existing = db.get(Txn, txn_id)

        if existing:
            return jsonify({
                "txn_id": existing.txn_id,
                "grand_total": str(existing.grand_total),
                "tax_total": str(existing.tax_total),
            }), 200

        # Calculate transaction totals.
        calculation = calculate_transaction(data["lines"])

        # Check manager approval.
        approval = check_discount_approval(
            data,
            calculation
        )

        if isinstance(approval, str):
            return jsonify({"error": approval}), 403

        # Validate tenders.
        change, tender_error = validate_tenders(
            data["tenders"],
            calculation["grand_total"]
        )

        if tender_error:
            return jsonify({"error": tender_error}), 422

        # Create transaction.
        txn = Txn(
            txn_id=txn_id,
            store_id=STORE_ID,
            till_id=TILL_ID,
            cashier_id=data["cashier_id"],
            business_date=date.today(),
            status="completed",
            subtotal=calculation["subtotal"],
            discount_total=calculation["discount_total"],
            tax_total=calculation["tax_total"],
            grand_total=calculation["grand_total"],
            offline=False,
            synced_at=datetime.now(),
        )

        db.add(txn)

        # Create transaction lines.
        for index, line in enumerate(
            calculation["lines"],
            start=1
        ):
            db.add(TxnLine(
                txn_id=txn_id,
                line_no=index,
                sku_id=line["sku_id"],
                qty=line["qty"],
                unit_price=line["unit_price"],
                line_discount_pct=line["line_discount_pct"],
                tax_rate=line["tax_rate"],
                line_total=line["line_total"],
            ))

        # Create tenders.
        for index, tender in enumerate(
            data["tenders"],
            start=1
        ):
            db.add(Tender(
                txn_id=txn_id,
                seq=index,
                method=tender["method"],
                amount=money(tender["amount"]),
                reference=tender.get("reference"),
            ))

        # Record manager approval if supplied and required.
        if approval:
            db.add(ApprovalLog(
                txn_id=txn_id,
                action="discount_override",
                manager_id=approval["manager_id"],
                reason_code=approval["reason_code"],
                created_at=datetime.now(),
            ))

        db.commit()

        return jsonify({
            "txn_id": txn_id,
            "grand_total": str(calculation["grand_total"]),
            "tax_total": str(calculation["tax_total"]),
            "change": str(change),
        }), 201

    except IntegrityError:
        db.rollback()

        # A concurrent request may have inserted this ID.
        existing = db.get(Txn, txn_id)

        if existing:
            return jsonify({
                "txn_id": existing.txn_id,
                "grand_total": str(existing.grand_total),
                "tax_total": str(existing.tax_total),
            }), 200

        return jsonify({
            "error": "Database integrity error."
        }), 400

    except SQLAlchemyError:
        db.rollback()

        return jsonify({
            "error": "Database operation failed."
        }), 500

    finally:
        db.close()


@transactions_bp.route("/transactions/<string:txn_id>/void",methods=["POST"])
def void_transaction(txn_id):
    data = request.get_json(silent=True) or {}

    manager_id = data.get("manager_id")
    manager_pin = data.get("manager_pin")
    reason_code = data.get("reason_code")

    # Check manager credentials
    if (
        not MANAGER_ID
        or not MANAGER_PIN_HASH
        or manager_id != MANAGER_ID
        or not manager_pin
        or not check_password_hash(MANAGER_PIN_HASH, str(manager_pin))
    ):
        return jsonify({"error": "Manager authorization required"}), 403

    if not reason_code:
        return jsonify({"error": "reason_code is required"}), 400

    db = SessionLocal()

    try:
        txn = db.query(Txn).filter(
            Txn.txn_id == txn_id
        ).first()

        if txn is None:
            return jsonify({"error": "Transaction not found"}), 404

        if txn.business_date != date.today():
            return jsonify({
                "error": "Transaction can only be voided on the same business day"
            }), 422

        if txn.status != "completed":
            return jsonify({
                "error": "Only completed transactions can be voided"
            }), 422

        txn.status = "voided"

        approval = ApprovalLog(
            txn_id=txn.txn_id,
            action="void",
            manager_id=manager_id,
            reason_code=reason_code,
            created_at=datetime.now()
        )

        db.add(approval)
        db.commit()

        return jsonify({"status": "voided"}), 200

    except SQLAlchemyError:
        db.rollback()
        return jsonify({"error": "Database error"}), 500

    finally:
        db.close()