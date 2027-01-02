
from uuid import UUID

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from pos.central.services.role_required import role_required

from pos.central.extensions import db
from pos.central.models import Txn

from pos.central.services.transaction_service import (
    TransactionValidationError,
    TenderMismatchError,
    validate_transaction_payload,
    calculate_transaction_totals,
    validate_tenders,
    save_transaction,
)


sync_bp = Blueprint(
    "sync",
    __name__,
    url_prefix="/api/v1",
)

MAX_SYNC_BATCH_SIZE = 500


@sync_bp.post("/sync")
@role_required("admin", "manager", "cashier")
def synchronize_transactions():
    """Receive and synchronize a batch of offline transactions."""

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    transactions = data.get("transactions")

    if not isinstance(transactions, list) or not transactions:
        return jsonify({
            "error": "transactions must be a non-empty list"
        }), 400

    if len(transactions) > MAX_SYNC_BATCH_SIZE:
        return jsonify({
            "error": "Maximum 500 transactions are allowed per batch"
        }), 400

    synced = []
    duplicates = []
    rejected = []

    for item in transactions:
        if not isinstance(item, dict):
            rejected.append({
                "txn_id": None,
                "reason": "Each transaction must be a JSON object",
            })
            continue

        txn_id = item.get("txn_id")

        try:
            txn_id = str(UUID(txn_id))
        except (ValueError, TypeError, AttributeError):
            rejected.append({
                "txn_id": txn_id,
                "reason": "Invalid transaction ID",
            })
            continue

        existing = db.session.get(Txn, txn_id)

        if existing:
            duplicates.append(txn_id)
            continue

        try:
            validate_transaction_payload(item)

            from datetime import date
            date.fromisoformat(item["business_date"])

            totals = calculate_transaction_totals(item["lines"])

            validate_tenders(
                item["tenders"],
                totals["grand_total"],
            )

            if totals["requires_manager_approval"]:
                rejected.append({
                    "txn_id": txn_id,
                    "reason": "Manager approval required",
                })
                continue

            save_transaction(
                txn_id,
                item,
                totals,
            )

            db.session.commit()
            synced.append(txn_id)

        except TenderMismatchError as error:
            db.session.rollback()
            rejected.append({
                "txn_id": txn_id,
                "reason": str(error),
            })

        except (TransactionValidationError, ValueError, TypeError) as error:
            db.session.rollback()
            rejected.append({
                "txn_id": txn_id,
                "reason": str(error),
            })

        except IntegrityError:
            db.session.rollback()

            existing = db.session.get(Txn, txn_id)

            if existing:
                duplicates.append(txn_id)
            else:
                rejected.append({
                    "txn_id": txn_id,
                    "reason": "Database constraint violation",
                })

        except Exception:
            db.session.rollback()
            rejected.append({
                "txn_id": txn_id,
                "reason": "Unable to save transaction",
            })

    return jsonify({
        "synced": synced,
        "duplicates": duplicates,
        "rejected": rejected,
        "summary": {
            "synced": len(synced),
            "duplicates": len(duplicates),
            "rejected": len(rejected),
        },
    }), 200
