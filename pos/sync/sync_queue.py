# pos/sync/sync_queue.py
# Till side of synchronisation (F-07).

BATCH_SIZE = 500


def sync_queue(queue, post_batch):
    """Send all queued sales to the server in batches of up to 500."""
    items = queue.get_all()
    rejected = []

    for start in range(0, len(items), BATCH_SIZE):
        batch = items[start:start + BATCH_SIZE]
        try:
            result = post_batch(batch)
        except Exception:
            break   # network problem: keep the rest in the queue
        queue.remove(result["accepted"] + result["duplicates"])
        rejected += result["rejected"]

    return {"remaining": queue.count(), "rejected": rejected}