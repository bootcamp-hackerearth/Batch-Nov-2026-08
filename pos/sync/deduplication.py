
from pos.domain.models import Transaction, TransactionLine, Tender
from pos.domain.totals import calculate_transaction_totals


def deduplicate_sync_batch(
    transactions: list[Transaction],
    lines: list[TransactionLine],
    tenders: list[Tender],
    existing_ids: set[str],
) -> dict:
    """
    Identify duplicate transactions and validate new transactions.
    Does not modify input data or access a database.
    """

    accepted = []
    duplicates = []
    rejected = []

    # Copy existing IDs to detect duplicates within this batch too.
    seen_ids = set(existing_ids)

    for transaction in transactions:
        txn_id = transaction.txn_id

        # Check database IDs and IDs already encountered in this batch.
        if txn_id in seen_ids:
            duplicates.append(txn_id)
            continue

        # Remember this ID so it cannot be processed twice.
        seen_ids.add(txn_id)

        transaction_lines = [
            line for line in lines if line.txn_id == txn_id
        ]

        transaction_tenders = [
            tender for tender in tenders if tender.txn_id == txn_id
        ]

        if not transaction_lines:
            rejected.append({
                "txn_id": txn_id,
                "reason": "Transaction must contain at least one line."
            })
            continue

        if not transaction_tenders:
            rejected.append({
                "txn_id": txn_id,
                "reason": "Transaction must contain at least one tender."
            })
            continue

        totals = calculate_transaction_totals(transaction_lines)

        if (
            totals["subtotal"] != transaction.subtotal
            or totals["discount_total"] != transaction.discount_total
            or totals["tax_total"] != transaction.tax_total
            or totals["grand_total"] != transaction.grand_total
        ):
            rejected.append({                           #dictionary with txn_id and reason
                "txn_id": txn_id,
                "reason": "Transaction totals do not match calculated totals."
            })
            continue

        tender_total = sum(
            tender.amount for tender in transaction_tenders
        )

        if tender_total < transaction.grand_total:
            rejected.append({
                "txn_id": txn_id,
                "reason": "Insufficient tender amount."
            })
            continue

        accepted.append(txn_id)

    return {
        "accepted": accepted,
        "duplicates": duplicates,
        "rejected": rejected,
    }
