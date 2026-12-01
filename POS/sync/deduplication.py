from pos.domain.totals import calculate_transaction_totals


def deduplicate(batch, existing_ids):
    seen = set(existing_ids)

    accepted = []
    duplicates = []
    rejected = []

    for txn in batch:
        txn_id = txn["txn_id"]

        if txn_id in seen:
            duplicates.append(txn_id)
            continue

        seen.add(txn_id)

        try:
            totals = calculate_transaction_totals(txn["lines"])

            if totals["grand_total"] != txn["grand_total"]:
                rejected.append({
                    "txn_id": txn_id,
                    "reason": "totals do not match"
                })
            else:
                accepted.append(txn)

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