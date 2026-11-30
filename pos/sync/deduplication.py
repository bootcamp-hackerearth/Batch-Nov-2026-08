# Sync deduplication (F-07), TDD section 15.
from pos.domain.totals import calculate_totals


def deduplicate(batch, existing_ids):
    """Sort a batch of queued transactions into accepted, duplicates and rejected.

    batch: list of dicts with txn_id, lines (TransactionLine list),
           tenders and grand_total
    existing_ids: txn_ids that are already stored
    """
    seen = set(existing_ids)
    accepted = []
    duplicates = []
    rejected = []

    for txn in batch:
        if txn["txn_id"] in seen:
            duplicates.append(txn["txn_id"])
            continue

        totals = calculate_totals(txn["lines"])
        if totals["grand_total"] != txn["grand_total"]:
            rejected.append({"txn_id": txn["txn_id"], "reason": "totals do not match"})
        else:
            accepted.append(txn)
            seen.add(txn["txn_id"])

    return {"accepted": accepted, "duplicates": duplicates, "rejected": rejected}