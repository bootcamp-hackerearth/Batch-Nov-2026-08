from typing import Callable, List, Set

def deduplicate_sync_batch(
    batch: List[dict],
    existing_txn_ids: Set[str],
    process_fn: Callable[[dict],None],
) ->dict:
    if len(batch)>500:
        raise ValueError("Cannot exceed 500 transaction in one syncing operation")
    accepted=[]
    rejected=[]
    duplicates=[]
    
    for payload in batch:
        txn_id=str(payload.get("txn_id","")).strip()
        if not txn_id:
            rejected.append({"txn_id":"", "reason": "missing txn_id "})
            continue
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
        "accepted":accepted,
        "rejected":rejected, 
        "duplicates":duplicates
        }