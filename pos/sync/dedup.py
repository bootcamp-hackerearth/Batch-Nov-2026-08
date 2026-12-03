from typing import Any, Callable, List, Set


def dedup_batch(
    batch: List[dict[str, Any]],
    existing_txn_ids: Set[str],
    process_fn: Callable[[dict[str, Any]], None],
) -> dict[str, Any]:
    # max 500 bills allowed in one sync batch (F-07)
    if len(batch) > 500:
        raise ValueError("cannot exceed 500 transactions in one sync batch")

    accepted: List[str] = []
    rejected: List[dict[str, str]] = []
    duplicates: List[str] = []

    for payload in batch:
        txn_id = str(payload.get("txn_id", "")).strip()
        if not txn_id:
            rejected.append({"txn_id": "", "reason": "missing txn_id"})
            continue

        # if already saved earlier, put in duplicates and skip (T-03)
        if txn_id in existing_txn_ids:
            duplicates.append(txn_id)
            continue

        try:
            process_fn(payload)
        except Exception as exc:
            rejected.append({"txn_id": txn_id, "reason": str(exc)})
            continue

        existing_txn_ids.add(txn_id)
        accepted.append(txn_id)

    return {
        "accepted": accepted,
        "rejected": rejected,
        "duplicates": duplicates,
    }
