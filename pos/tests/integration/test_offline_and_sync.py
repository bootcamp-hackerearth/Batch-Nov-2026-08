import inspect
import sqlite3
from datetime import datetime, timedelta

import pytest

from pos.domain.models import TransactionLine, make_tender
from pos.sync.sync_queue import sync_queue
from pos.till.offline_queue import OFFLINE_MESSAGE
from pos.till.offline_sale import complete_offline_sale

START = datetime(2026, 12, 2, 9, 0)


def fill(queue, n):
    for i in range(n):
        queue.add(str(i), {"txn_id": str(i)}, START)


# ---- F-06 offline queue ---------------------------------------------------

def test_empty_queue_is_not_limited(queue):
    assert queue.limit_reached(START) is False


def test_duplicate_txn_id_is_refused(queue):
    queue.add('a', {}, START)
    with pytest.raises(sqlite3.IntegrityError):
        queue.add('a', {}, START)


def test_len_iteration_order_and_remove(queue):
    queue.add('b', {"txn_id": "b"}, START + timedelta(minutes=1))
    queue.add('a', {"txn_id": "a"}, START)
    queue.add('c', {"txn_id": "c"}, START + timedelta(minutes=2))
    assert len(queue) == 3
    assert [p["txn_id"] for p in queue] == ['a', 'b', 'c']
    assert queue.get_all() == list(queue)
    assert inspect.isgenerator(iter(queue))
    queue.remove(['a', 'b'])
    assert len(queue) == 1


@pytest.mark.parametrize("method", ["card", "upi"])
@pytest.mark.parametrize("minutes, blocked", [(0, False), (239, False), (240, True), (241, True)])
def test_t06_time_limit(queue, method, minutes, blocked):
    queue.add('a', {"x": 1}, START)
    now = START + timedelta(minutes=minutes)
    risky = [make_tender('b', 1, method, 100, 'ref')]
    cash = [make_tender('b', 1, 'cash', 100)]
    assert queue.check_tenders(risky, now) == (OFFLINE_MESSAGE if blocked else None)
    assert queue.check_tenders(cash, now) is None            # cash is always allowed


def test_transaction_count_limit(queue):
    fill(queue, 4999)
    assert queue.limit_reached(START) is False
    queue.add('last', {}, START)
    assert queue.limit_reached(START) is True


# ---- offline sale flow ----------------------------------------------------

def offline_sale(queue, txn_id, line, tenders, now=START, **kwargs):
    return complete_offline_sale(queue, txn_id, 'S001', 'T01', 'C01', '2026-12-02',
                                 [line], tenders, now=now, **kwargs)


def test_offline_sale_is_queued(queue, line):
    result = offline_sale(queue, 'a', line, [make_tender('a', 1, 'cash', 212400)])
    assert result["valid"] is True
    assert len(queue) == 1
    payload = queue.get_all()[0]
    assert payload["txn_id"] == 'a'
    assert payload["grand_total"] == 212400
    assert payload["offline"] is True
    assert payload["lines"][0]["sku_id"] == 'SKU001'
    assert payload["tenders"][0]["method"] == 'cash'


def test_t06_card_refused_after_limit_but_cash_allowed(queue, line):
    offline_sale(queue, 'a', line, [make_tender('a', 1, 'cash', 212400)])
    late = START + timedelta(hours=4, minutes=1)

    card = offline_sale(queue, 'b', line, [make_tender('b', 1, 'card', 212400, 'tok')], now=late)
    assert card["valid"] is False
    assert card["error"] == OFFLINE_MESSAGE
    assert len(queue) == 1                                    # the refused sale was not saved

    cash = offline_sale(queue, 'c', line, [make_tender('c', 1, 'cash', 212400)], now=late)
    assert cash["valid"] is True
    assert len(queue) == 2


def test_invalid_offline_sale_is_not_queued(queue, line):
    result = offline_sale(queue, 'a', line, [make_tender('a', 1, 'cash', 100)])
    assert result["valid"] is False
    assert len(queue) == 0


def test_manager_approval_is_stored_with_the_sale(queue):
    big = TransactionLine('a', 1, 'SKU001', 2, 118000, 12, 18)
    result = offline_sale(queue, 'a', big, [make_tender('a', 1, 'cash', 207680)],
                          manager_id='M01', manager_pin='1234', reason_code='price_match')
    assert result["valid"] is True
    assert queue.get_all()[0]["approval"]["action"] == "discount_override"


# ---- F-07 sync ------------------------------------------------------------

def accept_all(batch):
    return {"accepted": [t["txn_id"] for t in batch], "duplicates": [], "rejected": []}


def test_sync_sends_batches_of_500(queue):
    fill(queue, 1200)
    sizes = []

    def post(batch):
        sizes.append(len(batch))
        return accept_all(batch)

    result = sync_queue(queue, post)
    assert sizes == [500, 500, 200]
    assert result == {"remaining": 0, "rejected": []}


def test_sync_removes_duplicates_the_server_already_has(queue):
    fill(queue, 3)

    def post(batch):
        return {"accepted": [], "duplicates": [t["txn_id"] for t in batch], "rejected": []}

    assert sync_queue(queue, post)["remaining"] == 0


def test_sync_keeps_rejected_sales(queue):
    fill(queue, 3)

    def post(batch):
        return {"accepted": ['0', '2'], "duplicates": [],
                "rejected": [{"txn_id": "1", "reason": "bad totals"}]}

    result = sync_queue(queue, post)
    assert result["remaining"] == 1
    assert result["rejected"] == [{"txn_id": "1", "reason": "bad totals"}]
    assert [p["txn_id"] for p in queue] == ['1']


def test_sync_stops_when_network_fails(queue):
    fill(queue, 3)
    calls = []

    def broken_post(batch):
        calls.append(1)
        raise ConnectionError("network down")

    result = sync_queue(queue, broken_post)
    assert result["remaining"] == 3                           # nothing lost
    assert len(calls) == 3                                    # retried 3 times, then gave up


# ---- with statement -------------------------------------------------------

def test_queue_works_as_a_context_manager_and_closes():
    from pos.till.offline_queue import OfflineQueue

    with OfflineQueue(':memory:') as q:
        q.add('a', {"txn_id": "a"}, START)
        assert len(q) == 1
    with pytest.raises(sqlite3.ProgrammingError):    # connection is closed
        q.add('b', {}, START)