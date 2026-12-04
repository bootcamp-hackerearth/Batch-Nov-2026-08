import inspect

import pytest

from pos.reports.reconciliation import reconcile
from pos.sync.deduplication import deduplicate
from pos.sync.sync_queue import batches


def queued(txn_id, line, grand_total=212400):
    return {"txn_id": txn_id, "lines": [line], "tenders": [], "grand_total": grand_total}


# ---- F-07 deduplication ---------------------------------------------------

def test_t03_same_txn_posted_twice(line):
    result = deduplicate([queued('a', line), queued('a', line)], [])
    assert len(result["accepted"]) == 1
    assert result["duplicates"] == ['a']
    assert result["rejected"] == []


def test_already_stored_txn_is_a_duplicate(line):
    result = deduplicate([queued('a', line)], ['a'])
    assert result["accepted"] == []
    assert result["duplicates"] == ['a']


def test_wrong_totals_are_rejected(line):
    result = deduplicate([queued('b', line, grand_total=999)], [])
    assert result["accepted"] == []
    assert result["rejected"] == [{"txn_id": "b", "reason": "totals do not match"}]


def test_mixed_batch(line):
    batch = [queued('a', line), queued('b', line), queued('c', line, 1)]
    result = deduplicate(batch, ['a'])
    assert [t["txn_id"] for t in result["accepted"]] == ['b']
    assert result["duplicates"] == ['a']
    assert result["rejected"][0]["txn_id"] == 'c'


# ---- batches generator ----------------------------------------------------

@pytest.mark.parametrize("total, expected", [(0, []), (1, [1]), (500, [500]),
                                             (501, [500, 1]), (1200, [500, 500, 200])])
def test_batches_sizes(total, expected):
    assert [len(b) for b in batches(list(range(total)))] == expected


def test_batches_is_a_generator():
    assert inspect.isgenerator(batches([1, 2, 3]))


# ---- F-08 reconciliation --------------------------------------------------

@pytest.mark.parametrize("sales, refunds, tenders, change, difference", [
    (1000000, 0, 1000000, 0, 0),
    (1000000, 0, 995000, 0, 5000),         # T-07: 10,000.00 vs 9,950.00
    (100000, 20000, 90000, 10000, 0),      # refunds and change balance out
    (1000000, 0, 1005000, 0, -5000),       # more tendered than sold
])
def test_reconcile_difference(sales, refunds, tenders, change, difference):
    result = reconcile('T01', '2026-12-02', sales, refunds, tenders, change)
    assert result["difference"] == difference
    assert len(result["exceptions"]) == (0 if difference == 0 else 1)


def test_t07_exception_row():
    result = reconcile('T01', '2026-12-02', 1000000, 0, 995000, 0)
    assert result["exceptions"] == [{"till_id": "T01", "business_date": "2026-12-02",
                                     "difference": 5000}]