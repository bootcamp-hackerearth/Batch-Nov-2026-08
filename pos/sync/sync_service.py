
import json
import sqlite3
from decimal import Decimal
from datetime import date, datetime

from pos.domain.models import Transaction, TransactionLine, Tender
from pos.sync.offline_queue import (
    get_pending_transactions,
    update_transaction_status,
)
from pos.sync.deduplication import deduplicate_sync_batch


def convert_pending_transaction(row):
    """Convert stored JSON data back into Python model objects."""

    transaction_data = json.loads(row["transaction_data"])
    lines_data = json.loads(row["lines_data"])
    tenders_data = json.loads(row["tenders_data"])

    transaction = Transaction(
        txn_id=transaction_data["txn_id"],
        store_id=transaction_data["store_id"],
        till_id=transaction_data["till_id"],
        cashier_id=transaction_data["cashier_id"],
        business_date=date.fromisoformat(
            transaction_data["business_date"]
        ),
        status=transaction_data["status"],
        subtotal=transaction_data["subtotal"],
        discount_total=transaction_data["discount_total"],
        tax_total=transaction_data["tax_total"],
        grand_total=transaction_data["grand_total"],
        change_given=transaction_data.get("change_given", 0),
        offline=transaction_data["offline"],
        synced_at=(
            datetime.fromisoformat(transaction_data["synced_at"])
            if transaction_data["synced_at"] else None
        ),
    )

    lines = [
        TransactionLine(
            txn_id=item["txn_id"],
            line_no=item["line_no"],
            sku_id=item["sku_id"],
            qty=item["qty"],
            unit_price=item["unit_price"],
            line_discount_pct=Decimal(item["line_discount_pct"]),
            tax_rate=Decimal(item["tax_rate"]),
            line_total=item["line_total"],
        )
        for item in lines_data
    ]

    tenders = [
        Tender(
            txn_id=item["txn_id"],
            seq=item["seq"],
            method=item["method"],
            amount=item["amount"],
            reference=item["reference"],
        )
        for item in tenders_data
    ]

    return transaction, lines, tenders


def synchronize_pending_transactions(
    existing_ids: set[str],
    send_to_central,
    db_path,
):
    """Validate and synchronize pending offline transactions."""

    pending = get_pending_transactions(db_path)

    if not pending:
        return {
            "synced": [],
            "duplicates": [],
            "rejected": [],
        }

    transactions = []
    all_lines = []
    all_tenders = []

    for row in pending:
        transaction, lines, tenders = convert_pending_transaction(row)

        transactions.append(transaction)
        all_lines.extend(lines)
        all_tenders.extend(tenders)

    result = deduplicate_sync_batch(
        transactions,
        all_lines,
        all_tenders,
        existing_ids,
    )

    for txn_id in result["accepted"]:
        transaction, lines, tenders = next(
            item for item in [
                convert_pending_transaction(row) for row in pending
            ]
            if item[0].txn_id == txn_id
        )

        send_to_central(transaction, lines, tenders)

        update_transaction_status(
            txn_id, "synced", db_path
        )

    for txn_id in result["duplicates"]:
        update_transaction_status(
            txn_id, "duplicate", db_path
        )

    for item in result["rejected"]:
        update_transaction_status(
            item["txn_id"], "rejected", db_path
        )

    return {
        "synced": result["accepted"],
        "duplicates": result["duplicates"],
        "rejected": result["rejected"],
    }
