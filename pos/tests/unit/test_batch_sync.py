
import pytest

from pos.sync.batch_sync import create_sync_batches


def test_empty_transactions():
    assert create_sync_batches([]) == []


def test_transactions_within_one_batch():
    transactions = list(range(300))

    batches = create_sync_batches(transactions)

    assert len(batches) == 1
    assert len(batches[0]) == 300


def test_transactions_split_into_batches():
    transactions = list(range(1200))

    batches = create_sync_batches(transactions)

    assert len(batches) == 3
    assert len(batches[0]) == 500
    assert len(batches[1]) == 500
    assert len(batches[2]) == 200


def test_batch_size_cannot_exceed_500():
    with pytest.raises(ValueError):
        create_sync_batches(list(range(100)), 501)


def test_invalid_batch_size():
    with pytest.raises(ValueError):
        create_sync_batches(list(range(100)), 0)


from pos.sync.batch_sync import synchronize_in_batches


def test_synchronize_in_batches():
    transactions = list(range(1200))
    submitted_batches = []

    def fake_post_batch(batch):
        submitted_batches.append(batch)
        return {"received": len(batch), "success": True}

    results = synchronize_in_batches(
        transactions,
        fake_post_batch,
    )

    assert len(submitted_batches) == 3
    assert len(submitted_batches[0]) == 500
    assert len(submitted_batches[1]) == 500
    assert len(submitted_batches[2]) == 200
    assert len(results) == 3
    assert all(result["success"] for result in results)


def test_empty_batch_submission():
    submitted_batches = []

    def fake_post_batch(batch):
        submitted_batches.append(batch)
        return {"success": True}

    results = synchronize_in_batches([], fake_post_batch)

    assert submitted_batches == []
    assert results == []
