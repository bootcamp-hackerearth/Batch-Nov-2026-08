# pos/sync/sync_queue.py
from pos.decorators import timed, retry

BATCH_SIZE = 500


def batches(items, size=BATCH_SIZE):
    """Generator: yield the items in chunks of up to `size`, one chunk at a time.""" #700 -> 500,200
    for start in range(0, len(items), size):
        yield items[start:start + size]


@retry(3)
def send_batch(post_batch, batch):
    """Send one batch, trying up to 3 times if the network fails."""
    return post_batch(batch)


@timed
def sync_queue(queue, post_batch):
    """Send all queued sales to the server in batches of up to 500."""
    items = queue.get_all()
    rejected = []

    for batch in batches(items):
        try:
            result = send_batch(post_batch, batch)
        except Exception:
            break   # still failing after 3 tries: keep the rest in the queue
        queue.remove(result["accepted"] + result["duplicates"])
        rejected += result["rejected"]

    return {"remaining": queue.count(), "rejected": rejected}