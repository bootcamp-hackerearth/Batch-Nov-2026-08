
def create_sync_batches(transactions, batch_size=500):
    """Split transactions into batches of up to 500."""

    if batch_size <= 0 or batch_size > 500:
        raise ValueError("Batch size must be between 1 and 500.")

    batches = []

    for start in range(0, len(transactions), batch_size):
        batch = transactions[start:start + batch_size]
        batches.append(batch)

    return batches

def synchronize_in_batches(transactions, post_batch):
    """Submit transactions to the central service in batches."""

    batches = create_sync_batches(transactions)

    results = []

    for batch in batches:
        response = post_batch(batch)
        results.append(response)

    return results
