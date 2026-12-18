
import uuid
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from uuid import UUID
from sqlalchemy import func
from pos.reports.reconciliation import reconcile_day

from flask import Blueprint, request, jsonify

from pos.config import STORE_ID, TILL_ID
from pos.database.connection import SessionLocal
from pos.database.models import (
    Txn,
    TxnLine,
    Tender,
    ApprovalRecord,
    ReturnRecord
)
from pos.domain.totals import calculate_transaction_totals
from pos.domain.manager_approval import verify_manager
from pos.domain.sales import void_transaction
from pos.domain.returns import create_no_receipt_return, validate_return_window
from pos.sync.deduplication import deduplicate


transactions_bp = Blueprint("transactions", __name__)


# 1. CREATE TRANSACTION
@transactions_bp.route("/api/v1/transactions", methods=["POST"])
def create_transaction():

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

    lines = data.get("lines")
    tenders = data.get("tenders")

    if not isinstance(lines, list) or not lines:
        return jsonify({"error": "Valid transaction lines are required"}), 400

    if not isinstance(tenders, list) or not tenders:
        return jsonify({"error": "Valid tenders are required"}), 400

    db = SessionLocal()

    try:
        existing = db.get(Txn, txn_id)

        if existing:
            return jsonify({
                "txn_id": existing.txn_id,
                "grand_total": str(existing.grand_total),
                "tax_total": str(existing.tax_total)
            }), 200

        # Prepare sale lines
        calculated_lines = []

        for line in lines:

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

        totals = calculate_transaction_totals(calculated_lines)

        # Check manager approval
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

        # Validate tenders
        tender_total = 0
        tender_records = []

        for index, item in enumerate(tenders, start=1):

            if not isinstance(item, dict):
                return jsonify({"error": "Invalid tender"}), 400

            amount = int(Decimal(str(item["amount"])) * 100)
            method = item["method"].lower()
            reference = item.get("reference")

            if amount <= 0:
                return jsonify({
                    "error": "Tender amount must be positive"
                }), 400

            if method not in ["cash", "card", "upi", "gift_card"]:
                return jsonify({
                    "error": "Invalid payment method"
                }), 400

            if method != "cash" and not reference:
                return jsonify({
                    "error": "Payment reference required"
                }), 400

            if (
                method == "card"
                and str(reference).isdigit()
                and len(str(reference)) >= 13
            ):
                return jsonify({
                    "error": "Card number cannot be stored"
                }), 400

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

        # Save transaction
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

        # Save purchased products
        for line in totals["lines"]:

            original = calculated_lines[line["line_no"] - 1]

            db.add(TxnLine(
                txn_id=txn_id,
                line_no=line["line_no"],
                sku_id=line["sku_id"],
                qty=original["qty"],
                unit_price=Decimal(original["unit_price"]) / 100,
                line_discount_pct=original["line_discount_pct"],
                tax_rate=int(original["tax_rate"]),
                line_total=Decimal(line["line_total"]) / 100
            ))

        # Save payments
        for item in tender_records:

            db.add(Tender(
                txn_id=txn_id,
                seq=item["seq"],
                method=item["method"],
                amount=Decimal(item["amount"]) / 100,
                reference=item["reference"]
            ))

        # Save manager approval
        if approval_required:

            db.add(ApprovalRecord(
                id=str(uuid.uuid4()),
                txn_id=txn_id,
                action="discount_override",
                manager_id=manager_id,
                reason_code=reason_code
            ))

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
        return jsonify({
            "error": "Unable to save transaction"
        }), 500

    finally:
        db.close()


# 2. RETURN WITH RECEIPT
@transactions_bp.route(
    "/api/v1/transactions/<txn_id>/returns",
    methods=["POST"]
)
def return_transaction(txn_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Bad request body"}), 400

    lines = data.get("lines")
    refund_tender = data.get("refund_tender")

    if not isinstance(lines, list) or not lines:
        return jsonify({"error": "Return lines are required"}), 400

    if refund_tender not in ["cash", "card", "upi", "gift_card"]:
        return jsonify({"error": "Invalid refund tender"}), 400

    db = SessionLocal()

    try:
        txn = db.get(Txn, txn_id)

        if txn is None or txn.status not in [
            "completed",
            "partially_returned"
        ]:
            return jsonify({
                "error": "Transaction not found or not returnable"
            }), 404

        try:
            validate_return_window(txn.business_date)
        except ValueError as error:
            return jsonify({"error": str(error)}), 422

        refund_total = Decimal("0.00")
        return_records = []
        pending_quantities = {}

        for item in lines:

            if not isinstance(item, dict):
                return jsonify({"error": "Invalid return line"}), 400

            try:
                line_no = int(item["line_no"])
                qty = int(item["qty"])
            except (KeyError, TypeError, ValueError):
                return jsonify({
                    "error": "Invalid line number or quantity"
                }), 400

            if qty <= 0:
                return jsonify({
                    "error": "Quantity must be positive"
                }), 400

            original = db.get(TxnLine, (txn_id, line_no))

            if original is None:
                return jsonify({
                    "error": "Original sale line not found"
                }), 422

            previous = db.query(ReturnRecord).filter_by(
                original_txn_id=txn_id,
                line_no=line_no
            ).all()

            already_returned = sum(
                record.qty_returned for record in previous
            )

            already_requested = pending_quantities.get(line_no, 0)

            if already_returned + already_requested + qty > original.qty:
                return jsonify({
                    "error": "Return quantity exceeds sold quantity"
                }), 422

            pending_quantities[line_no] = already_requested + qty

            refund = original.unit_price * qty
            refund_total += refund

            return_records.append(ReturnRecord(
                return_id=str(uuid.uuid4()),
                original_txn_id=txn_id,
                mobile=None,
                line_no=line_no,
                sku_id=original.sku_id,
                qty_returned=qty,
                refund_amount=refund,
                refund_tender=refund_tender
            ))

        # Check whether all products were returned
        all_returned = True

        for original in db.query(TxnLine).filter_by(
            txn_id=txn_id
        ).all():

            previous = db.query(ReturnRecord).filter_by(
                original_txn_id=txn_id,
                line_no=original.line_no
            ).all()

            old_qty = sum(
                record.qty_returned for record in previous
            )

            new_qty = sum(
                record.qty_returned
                for record in return_records
                if record.line_no == original.line_no
            )

            if old_qty + new_qty < original.qty:
                all_returned = False

        for record in return_records:
            db.add(record)

        txn.status = (
            "returned" if all_returned else "partially_returned"
        )

        db.commit()

        return jsonify({
            "return_id": return_records[0].return_id,
            "refund_amount": str(refund_total)
        }), 201

    except Exception as error:
        db.rollback()
        # Temporary diagnostic detail to identify the database/runtime error.
        print("RETURN ERROR:", repr(error))
        return jsonify({
            "error": str(error)
        }), 500

    finally:
        db.close()


# 3. RETURN WITHOUT RECEIPT
@transactions_bp.route(
    "/api/v1/returns/no-receipt",
    methods=["POST"]
)
def no_receipt_return():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Bad request body"}), 400

    mobile = data.get("mobile")
    lines = data.get("lines")

    if not isinstance(mobile, str) or not mobile.strip():
        return jsonify({"error": "Mobile is required"}), 400

    if not isinstance(lines, list) or not lines:
        return jsonify({"error": "Return lines are required"}), 400

    db = SessionLocal()

    try:
        start = datetime.combine(date.today(), time.min)
        end = start + timedelta(days=1)

        previous_returns = db.query(ReturnRecord).filter(
            ReturnRecord.mobile == mobile,
            ReturnRecord.original_txn_id.is_(None),
            ReturnRecord.created_at >= start,
            ReturnRecord.created_at < end
        ).all()

        daily_total = sum(
            int(record.refund_amount * 100)
            for record in previous_returns
        )

        refund_total = Decimal("0.00")
        prepared_lines = []

        for item in lines:

            if not isinstance(item, dict):
                return jsonify({"error": "Invalid return line"}), 400

            try:
                sku_id = str(item["sku_id"]).strip()
                qty = int(item["qty"])
                unit_price = Decimal(str(item["unit_price"]))
            except (KeyError, TypeError, ValueError, ArithmeticError):
                return jsonify({
                    "error": "Invalid return line details"
                }), 400

            if not sku_id or qty <= 0 or unit_price <= 0:
                return jsonify({
                    "error": "Invalid SKU, quantity or price"
                }), 400

            amount = unit_price * qty
            refund_total += amount

            prepared_lines.append({
                "sku_id": sku_id,
                "qty": qty,
                "refund": amount
            })

        refund_paise = int(refund_total * 100)

        manager_id = data.get("manager_id")
        manager_pin = data.get("manager_pin")

        try:
            create_no_receipt_return(
                mobile=mobile,
                refund_amount=refund_paise,
                daily_total=daily_total,
                manager_pin=manager_pin,
                manager_id=manager_id
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 403

        if (
            refund_paise > 100000
            and not verify_manager(manager_id, manager_pin)
        ):
            return jsonify({
                "error": "Manager PIN approval required"
            }), 403

        return_id = str(uuid.uuid4())

        for index, item in enumerate(prepared_lines):

            record_id = (
                return_id if index == 0 else str(uuid.uuid4())
            )

            db.add(ReturnRecord(
                return_id=record_id,
                original_txn_id=None,
                mobile=mobile,
                line_no=None,
                sku_id=item["sku_id"],
                qty_returned=item["qty"],
                refund_amount=item["refund"],
                refund_tender="cash"
            ))

        db.commit()

        return jsonify({
            "return_id": return_id,
            "refund_amount": str(refund_total)
        }), 201

    except Exception:
        db.rollback()
        return jsonify({
            "error": "Unable to process no-receipt return"
        }), 500

    finally:
        db.close()


# 4. VOID TRANSACTION
@transactions_bp.route(
    "/api/v1/transactions/<txn_id>/void",
    methods=["POST"]
)
def void_transaction_api(txn_id):

    data = request.get_json(silent=True) or {}

    manager_id = data.get("manager_id")
    manager_pin = data.get("manager_pin")
    reason_code = data.get("reason_code", "other")

    if not manager_id or not manager_pin:
        return jsonify({
            "error": "Manager ID and PIN are required"
        }), 403

    if not verify_manager(manager_id, manager_pin):
        return jsonify({
            "error": "Invalid manager credentials"
        }), 403

    db = SessionLocal()

    try:
        txn = db.query(Txn).filter_by(txn_id=txn_id).first()

        if txn is None:
            return jsonify({
                "error": "Transaction not found"
            }), 404

        try:
            result = void_transaction(
                txn,
                manager_id,
                date.today()
            )
        except ValueError as error:
            return jsonify({"error": str(error)}), 422

        approval = ApprovalRecord(
            id=str(uuid.uuid4()),
            txn_id=txn_id,
            action="void",
            manager_id=manager_id,
            reason_code=reason_code
        )

        db.add(approval)
        db.commit()

        return jsonify(result), 200

    except Exception:
        db.rollback()
        return jsonify({
            "error": "Unable to void transaction"
        }), 500

    finally:
        db.close()


# 5. SYNC OFFLINE TRANSACTIONS
@transactions_bp.route("/api/v1/sync", methods=["POST"])
def sync_transactions():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Bad request body"}), 400

    batch = data.get("transactions")

    # Check transaction list
    if not isinstance(batch, list):
        return jsonify({
            "error": "Transactions must be provided as a list"
        }), 400

    # Maximum batch size is 500
    if len(batch) > 500:
        return jsonify({
            "error": "Batch cannot contain more than 500 transactions"
        }), 400

    db = SessionLocal()

    try:
        # Get existing transaction IDs
        existing_transactions = db.query(Txn.txn_id).all()
        existing_ids = [item[0] for item in existing_transactions]

        # Check duplicates and validate totals
        result = deduplicate(batch, existing_ids)

        # Save accepted transactions
        for item in result["accepted"]:

            txn_id = item["txn_id"]

            # Prepare line numbers
            prepared_lines = []

            for index, original_line in enumerate(
                item["lines"],
                start=1
            ):
                line = dict(original_line)
                line.setdefault("line_no", index)
                prepared_lines.append(line)

            # Calculate transaction totals
            totals = calculate_transaction_totals(
                prepared_lines,
                item.get("cart_discount_pct", 0)
            )

            business_date = date.fromisoformat(
                item.get(
                    "business_date",
                    date.today().isoformat()
                )
            )

            txn = Txn(
                txn_id=txn_id,
                store_id=item.get("store_id", STORE_ID),
                till_id=item.get("till_id", TILL_ID),
                cashier_id=item.get("cashier_id", "C001"),
                business_date=business_date,
                status="completed",
                subtotal=Decimal(totals["subtotal"]) / 100,
                discount_total=Decimal(totals["discount_total"]) / 100,
                tax_total=Decimal(totals["tax_total"]) / 100,
                grand_total=Decimal(totals["grand_total"]) / 100,
                offline=False,
                synced_at=datetime.now()
            )

            db.add(txn)

            # Save product lines
            for line in totals["lines"]:

                original = prepared_lines[line["line_no"] - 1]

                db.add(TxnLine(
                    txn_id=txn_id,
                    line_no=line["line_no"],
                    sku_id=line["sku_id"],
                    qty=original["qty"],
                    unit_price=Decimal(original["unit_price"]) / 100,
                    line_discount_pct=original.get(
                        "line_discount_pct", 0
                    ),
                    tax_rate=int(original.get("tax_rate", 18)),
                    line_total=Decimal(line["line_total"]) / 100
                ))

            # Save payment details if supplied
            for index, tender in enumerate(
                item.get("tenders", []),
                start=1
            ):
                db.add(Tender(
                    txn_id=txn_id,
                    seq=index,
                    method=tender["method"],
                    amount=Decimal(str(tender["amount"])) / 100,
                    reference=tender.get("reference")
                ))

        db.commit()

        return jsonify({
            "message": "Sync completed",
            "accepted": len(result["accepted"]),
            "duplicates": result["duplicates"],
            "rejected": result["rejected"]
        }), 200

    except (ValueError, KeyError, TypeError, ArithmeticError) as error:
        db.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        db.rollback()
        return jsonify({
            "error": "Unable to sync transactions"
        }), 500

    finally:
        db.close()

# 6. END OF DAY RECONCILIATION
@transactions_bp.route(
    "/api/v1/reconciliation",
    methods=["GET"]
)
def reconciliation_api():

    store_id = request.args.get("store_id")
    till_id = request.args.get("till_id")
    date_value = request.args.get("date")

    if store_id != STORE_ID or till_id != TILL_ID:
        return jsonify({
            "error": "Unknown store or till"
        }), 404

    if not date_value:
        return jsonify({
            "error": "Date is required"
        }), 400

    try:
        business_date = date.fromisoformat(date_value)
    except ValueError:
        return jsonify({
            "error": "Invalid date format. Use YYYY-MM-DD"
        }), 400

    db = SessionLocal()

    try:
        transactions = db.query(Txn).filter(
            Txn.store_id == store_id,
            Txn.till_id == till_id,
            Txn.business_date == business_date,
            Txn.status == "completed"
        ).all()

        txn_ids = [txn.txn_id for txn in transactions]

        tenders = db.query(Tender).filter(
            Tender.txn_id.in_(txn_ids)
        ).all() if txn_ids else []

        refunds = db.query(ReturnRecord).filter(
            ReturnRecord.original_txn_id.in_(txn_ids),
            ReturnRecord.created_at >= datetime.combine(
                business_date, time.min
            ),
            ReturnRecord.created_at < datetime.combine(
                business_date + timedelta(days=1), time.min
            )
        ).all() if txn_ids else []

        result = reconcile_day(
            transactions,
            [record.refund_amount for record in refunds],
            tenders,
            Decimal("0")
        )

        exceptions = []

        if result["difference"] != 0:
            exceptions.append({
                "type": "reconciliation_difference",
                "difference": str(result["difference"])
            })

        return jsonify({
            "difference": str(result["difference"]),
            "exceptions": exceptions
        }), 200

    finally:
        db.close()