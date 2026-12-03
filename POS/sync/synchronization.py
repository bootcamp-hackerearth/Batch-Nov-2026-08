
import requests


API_URL = "http://localhost:8000/api/v1/sync"
BATCH_SIZE = 500


def synchronise_transactions(queue, api_url=API_URL):

    results = {
        "synced": 0,
        "failed": 0
    }

    while True:

        batch = queue.get_pending_batch(BATCH_SIZE)

        if not batch:
            break

        transactions = [
            item["transaction"] for item in batch
        ]

        try:
            response = requests.post(
                api_url,
                json={"transactions": transactions},
                timeout=30
            )

            response.raise_for_status()

        except requests.RequestException:
            results["failed"] += len(batch)
            break

        # Mark transactions as synced only after
        # receiving a successful HTTP response.
        for item in batch:
            if queue.mark_as_synced(item["txn_id"]):
                results["synced"] += 1
            else:
                results["failed"] += 1

    return results
