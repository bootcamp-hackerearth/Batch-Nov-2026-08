import pytest

from pos.sync.synchronization import synchronise_transactions


class FakeQueue:

    def __init__(self, batches, failed_ids=None):
        self.batches = batches
        self.synced = []
        self.failed_ids = failed_ids or []

    def get_pending_batch(self, batch_size):
        assert batch_size == 500

        if self.batches:
            return self.batches.pop(0)

        return []

    def mark_as_synced(self, txn_id):
        if txn_id in self.failed_ids:
            return False

        self.synced.append(txn_id)
        return True


@pytest.fixture
def sample_batch():

    return [
        {"txn_id": "T001", "transaction": {"grand_total": 10000}},
        {"txn_id": "T002", "transaction": {"grand_total": 20000}}
    ]


def test_successful_synchronization(sample_batch):

    queue = FakeQueue([sample_batch])

    result = synchronise_transactions(queue)

    assert result["synced"] == 2
    assert result["failed"] == 0
    assert queue.synced == ["T001", "T002"]


def test_empty_queue():

    queue = FakeQueue([])

    result = synchronise_transactions(queue)

    assert result["synced"] == 0
    assert result["failed"] == 0


def test_mark_as_synced_failure(sample_batch):

    queue = FakeQueue(
        [sample_batch],
        failed_ids=["T002"]
    )

    result = synchronise_transactions(queue)

    assert result["synced"] == 1
    assert result["failed"] == 1


def test_multiple_batches():

    batch1 = [{"txn_id": "T001", "transaction": {}}]
    batch2 = [{"txn_id": "T002", "transaction": {}}]

    queue = FakeQueue([batch1, batch2])

    result = synchronise_transactions(queue)

    assert result["synced"] == 2
    assert result["failed"] == 0


def test_failed_transaction_not_marked_synced(sample_batch):

    queue = FakeQueue(
        [sample_batch],
        failed_ids=["T001"]
    )

    synchronise_transactions(queue)

    assert "T001" not in queue.synced
    assert "T002" in queue.synced
