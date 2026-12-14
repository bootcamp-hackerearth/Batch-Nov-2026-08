
from pos.domain.totals import calculate_transaction_totals


def deduplicate(batch, existing_ids):

    if len(batch) > 500:
        raise ValueError("Batch cannot contain more than 500 transactions")

    accepted = []
    duplicates = []
    rejected = []

    seen = set(existing_ids)

    for txn in batch:

        txn_id = txn.get("txn_id")

        if not txn_id:
            rejected.append({
                "txn_id": "",
                "reason": "Missing transaction ID"
            })
            continue

        if txn_id in seen:
            duplicates.append(txn_id)
            continue

        try:
            totals = calculate_transaction_totals(txn["lines"])

            if totals["grand_total"] != txn["grand_total"]:
                rejected.append({
                    "txn_id": txn_id,
                    "reason": "Transaction total does not match"
                })
            else:
                accepted.append(txn)
                seen.add(txn_id)

        except (ValueError, KeyError, TypeError) as error:
            rejected.append({
                "txn_id": txn_id,
                "reason": str(error)
            })

    return {
        "accepted": accepted,
        "duplicates": duplicates,
        "rejected": rejected
    }
