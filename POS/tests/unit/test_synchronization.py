import pytest
import requests
from unittest.mock import Mock

from pos.sync.synchronization import synchronise_transactions


class FakeQueue:

    def __init__(self, batches):
        self.batches = batches
        self.synced = []

    def get_pending_batch(self, batch_size):
        if self.batches:
            return self.batches.pop(0)
        return []

    def mark_as_synced(self, txn_id):
        self.synced.append(txn_id)
        return True


@pytest.fixture
def sample_batch():

    return [
        {
            "txn_id": "T001",
            "transaction": {
                "txn_id": "T001",
                "grand_total": 10000
            }
        },
        {
            "txn_id": "T002",
            "transaction": {
                "txn_id": "T002",
                "grand_total": 20000
            }
        }
    ]


def test_successful_synchronization(monkeypatch, sample_batch):

    queue = FakeQueue([sample_batch])

    mock_response = Mock()
    mock_response.raise_for_status.return_value = None

    mock_post = Mock(return_value=mock_response)

    monkeypatch.setattr(
        "pos.sync.synchronization.requests.post",
        mock_post
    )

    result = synchronise_transactions(queue)

    assert result["synced"] == 2
    assert result["failed"] == 0
    assert queue.synced == ["T001", "T002"]

    mock_post.assert_called_once()


def test_api_failure(monkeypatch, sample_batch):

    queue = FakeQueue([sample_batch])

    mock_post = Mock(
        side_effect=requests.ConnectionError("Connection failed")
    )

    monkeypatch.setattr(
        "pos.sync.synchronization.requests.post",
        mock_post
    )

    result = synchronise_transactions(queue)

    assert result["synced"] == 0
    assert result["failed"] == 2
    assert queue.synced == []


def test_http_error(monkeypatch, sample_batch):

    queue = FakeQueue([sample_batch])

    mock_response = Mock()
    mock_response.raise_for_status.side_effect = requests.HTTPError(
        "Server error"
    )

    mock_post = Mock(return_value=mock_response)

    monkeypatch.setattr(
        "pos.sync.synchronization.requests.post",
        mock_post
    )

    result = synchronise_transactions(queue)

    assert result["synced"] == 0
    assert result["failed"] == 2
    assert queue.synced == []


def test_empty_queue(monkeypatch):

    queue = FakeQueue([])

    mock_post = Mock()

    monkeypatch.setattr(
        "pos.sync.synchronization.requests.post",
        mock_post
    )

    result = synchronise_transactions(queue)

    assert result["synced"] == 0
    assert result["failed"] == 0

    mock_post.assert_not_called()


def test_mark_as_synced_failure(monkeypatch, sample_batch):

    queue = FakeQueue([sample_batch])

    # Simulate failure when marking transactions as synced
    queue.mark_as_synced = Mock(
        side_effect=[True, False]
    )

    mock_response = Mock()
    mock_response.raise_for_status.return_value = None

    mock_post = Mock(return_value=mock_response)

    monkeypatch.setattr(
        "pos.sync.synchronization.requests.post",
        mock_post
    )

    result = synchronise_transactions(queue)

    assert result["synced"] == 1
    assert result["failed"] == 1


def test_custom_api_url(monkeypatch, sample_batch):

    queue = FakeQueue([sample_batch])

    mock_response = Mock()
    mock_response.raise_for_status.return_value = None

    mock_post = Mock(return_value=mock_response)

    monkeypatch.setattr(
        "pos.sync.synchronization.requests.post",
        mock_post
    )

    custom_url = "http://localhost:9000/api/sync"

    synchronise_transactions(queue, api_url=custom_url)

    mock_post.assert_called_once_with(
        custom_url,
        json={"transactions": [
            item["transaction"] for item in sample_batch
        ]},
        timeout=30
    )