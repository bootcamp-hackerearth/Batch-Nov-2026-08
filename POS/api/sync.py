
import uuid
from datetime import date, datetime
from decimal import Decimal

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from pos.config import STORE_ID, TILL_ID
from pos.central.database import SessionLocal
from pos.central.models import Txn, TxnLine, Tender

from pos.api.routes import (
    calculate_transaction,
    validate_request,
    validate_tenders,
    check_discount_approval,
)

sync_bp = Blueprint("sync", __name__, url_prefix="/api/v1")

BATCH_SIZE = 500


@sync_bp.route("/sync", methods=["POST"])
def sync_transactions():

    data = request.get_json(silent=True) or {}
    transactions = data.get("transactions")

    if not isinstance(transactions, list):
        return jsonify({
            "error": "transactions must be a list"
        }), 400

    if len(transactions) > BATCH_SIZE:
        return jsonify({
            "error": "Batch size cannot exceed 500 transactions"
        }), 400

    accepted = []
    duplicates = []
    rejected = []

    for transaction in transactions:

        if not isinstance(transaction, dict):
            rejected.append({
                "txn_id": None,
                "reason": "Invalid transaction data"
            })
            continue

        txn_id = transaction.get("txn_id")

        if not txn_id:
            rejected.append({
                "txn_id": None,
                "reason": "txn_id is required"
            })
            continue

        try:
            txn_id = str(uuid.UUID(str(txn_id)))
        except (ValueError, TypeError, AttributeError):
            rejected.append({
                "txn_id": txn_id,
                "reason": "Invalid transaction UUID"
            })
            continue

        db = SessionLocal()

        try:
            # 1. Check duplicate transaction
            existing = db.get(Txn, txn_id)

            if existing:
                duplicates.append(txn_id)
                continue

            # 2. Validate transaction request
            validation_error = validate_request(transaction)

            if validation_error:
                rejected.append({
                    "txn_id": txn_id,
                    "reason": validation_error
                })
                continue

            # 3. Calculate transaction totals
            calculation = calculate_transaction(
                transaction["lines"]
            )

            # 4. Verify submitted totals
            for field in (
                "subtotal",
                "discount_total",
                "tax_total",
                "grand_total"
            ):
                if field not in transaction:
                    rejected.append({
                        "txn_id": txn_id,
                        "reason": f"{field} is required"
                    })
                    break

                try:
                    submitted = Decimal(str(transaction[field]))
                except Exception:
                    rejected.append({
                        "txn_id": txn_id,
                        "reason": f"Invalid {field}"
                    })
                    break

                if not submitted.is_finite() or submitted != calculation[field]:
                    rejected.append({
                        "txn_id": txn_id,
                        "reason": f"{field} does not match calculated total"
                    })
                    break
            else:
                # 5. Check discount approval
                approval = check_discount_approval(
                    transaction,
                    calculation
                )

                if isinstance(approval, str):
                    rejected.append({
                        "txn_id": txn_id,
                        "reason": approval
                    })
                    continue

                # 6. Validate tenders
                change, tender_error = validate_tenders(
                    transaction["tenders"],
                    calculation["grand_total"]
                )

                if tender_error:
                    rejected.append({
                        "txn_id": txn_id,
                        "reason": tender_error
                    })
                    continue

                # 7. Parse business date
                business_date = transaction.get("business_date")

                if business_date:
                    business_date = date.fromisoformat(
                        str(business_date)
                    )
                else:
                    business_date = date.today()

                # 8. Create transaction header
                txn = Txn(
                    txn_id=txn_id,
                    store_id=transaction.get("store_id", STORE_ID),
                    till_id=transaction.get("till_id", TILL_ID),
                    cashier_id=transaction["cashier_id"],
                    business_date=business_date,
                    status="completed",
                    subtotal=calculation["subtotal"],
                    discount_total=calculation["discount_total"],
                    tax_total=calculation["tax_total"],
                    grand_total=calculation["grand_total"],
                    offline=True,
                    synced_at=datetime.now()
                )

                db.add(txn)

                # 9. Create transaction lines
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
                        line_total=line["line_total"]
                    ))

                # 10. Create tenders
                for index, tender_data in enumerate(
                    transaction["tenders"],
                    start=1
                ):
                    db.add(Tender(
                        txn_id=txn_id,
                        seq=index,
                        method=tender_data["method"],
                        amount=Decimal(str(tender_data["amount"])),
                        reference=tender_data.get("reference")
                    ))

                # 11. Save this transaction
                db.commit()
                accepted.append(txn_id)

        except (ValueError, TypeError, KeyError) as error:
            db.rollback()
            rejected.append({
                "txn_id": txn_id,
                "reason": str(error)
            })

        except IntegrityError:
            db.rollback()

            # Handle a duplicate inserted by another request
            existing = db.get(Txn, txn_id)

            if existing:
                duplicates.append(txn_id)
            else:
                rejected.append({
                    "txn_id": txn_id,
                    "reason": "Database integrity error"
                })

        except SQLAlchemyError:
            db.rollback()
            rejected.append({
                "txn_id": txn_id,
                "reason": "Database operation failed"
            })

        finally:
            db.close()

    return jsonify({
        "accepted": accepted,
        "duplicates": duplicates,
        "rejected": rejected
    }), 200
