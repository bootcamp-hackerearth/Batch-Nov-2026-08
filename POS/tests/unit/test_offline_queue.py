
import pytest # type: ignore

from pos.till.offline_queue import OfflineQueue


def test_add_completed_transaction(tmp_path):

    db_path = tmp_path / "test.db"
    queue = OfflineQueue(db_path)

    transaction = {
        "txn_id": "TXN001",
        "status": "completed",
        "grand_total": 25000
    }

    result = queue.add_transaction(transaction)

    assert result == "queued"


def test_get_pending_transactions(tmp_path):

    queue = OfflineQueue(tmp_path / "test.db")

    transaction = {
        "txn_id": "TXN002",
        "status": "completed",
        "grand_total": 30000
    }

    queue.add_transaction(transaction)

    pending = queue.get_pending_transactions()

    assert len(pending) == 1
    assert pending[0]["txn_id"] == "TXN002"


def test_mark_transaction_as_synced(tmp_path):

    queue = OfflineQueue(tmp_path / "test.db")

    transaction = {
        "txn_id": "TXN003",
        "status": "completed",
        "grand_total": 40000
    }

    queue.add_transaction(transaction)

    result = queue.mark_as_synced("TXN003")

    assert result is True
    assert queue.get_pending_transactions() == []


def test_duplicate_transaction(tmp_path):

    queue = OfflineQueue(tmp_path / "test.db")

    transaction = {
        "txn_id": "TXN004",
        "status": "completed",
        "grand_total": 50000
    }

    queue.add_transaction(transaction)

    result = queue.add_transaction(transaction)

    assert result == "already_queued"


def test_incomplete_transaction_rejected(tmp_path):

    queue = OfflineQueue(tmp_path / "test.db")

    transaction = {
        "txn_id": "TXN005",
        "status": "pending",
        "grand_total": 50000
    }

    with pytest.raises(ValueError):
        queue.add_transaction(transaction)
