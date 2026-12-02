from ast import ExtSlice
from pos.sync.dedup import deduplicate_sync_batch
from pos.till.offline_queue import OfflineQueue


def sync_queued_transactions(
    queue: OfflineQueue,
    existing_txn_ids,
    process_fn
):
    batch = queue.get_batch(limit=500)

    if not batch:
        return {"accepted": [], "duplicates": [], "rejected": []}

    result=deduplicate_sync_batch(batch, existing_txn_ids, process_fn)

    queue.remove_synced(result["accepted"]+ result['duplicates'])

    return result



    