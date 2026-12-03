
import pytest # type: ignore
import sqlite3
import pytest
from datetime import datetime, timedelta

from pos.till.offline_queue import OfflineQueue
import pytest
from pos.till.offline_queue import OfflineQueue


@pytest.fixture
def queue(tmp_path):
    db_path = tmp_path / "test_offline_queue.db"
    return OfflineQueue(db_path)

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



from datetime import datetime, timedelta


def test_offline_transaction_limit(queue):

    now = datetime.now().isoformat()

    with sqlite3.connect(queue.db_path) as conn:
        conn.executemany("""
            INSERT INTO offline_transactions
            (txn_id, transaction_data, status, created_at)
            VALUES (?, ?, 'pending', ?)
        """, [
            (f"TXN{i}", '{"txn_id": "test"}', now)
            for i in range(5000)
        ])

    transaction = {
        "txn_id": "TXN5001",
        "status": "completed"
    }

    with pytest.raises(ValueError, match="5000"):
        queue.add_transaction(transaction)


def test_offline_time_limit(queue):

    old_time = (
        datetime.now() - timedelta(hours=4, minutes=1)
    ).isoformat()

    with sqlite3.connect(queue.db_path) as conn:
        conn.execute("""
            INSERT INTO offline_transactions
            (txn_id, transaction_data, status, created_at)
            VALUES (?, ?, 'pending', ?)
        """, ("TXN_OLD", '{"txn_id": "TXN_OLD"}', old_time))

    transaction = {
        "txn_id": "TXN_NEW",
        "status": "completed"
    }

    with pytest.raises(ValueError, match="4 hours"):
        queue.add_transaction(transaction)
