# pos/tests/conftest.py - fixtures shared by all tests
from datetime import date

import pytest

from pos.domain.models import Transaction, TransactionLine
from pos.till.offline_queue import OfflineQueue


@pytest.fixture
def line():
    """The T-01 line: 2 x 1180.00, 10% discount, 18% tax (all in paise)."""
    return TransactionLine('a', 1, 'SKU001', 2, 118000, 10, 18)


@pytest.fixture
def completed_txn():
    """A completed sale made on 2026-12-02."""
    return Transaction('a', 'S001', 'T01', 'C01', date(2026, 12, 2), status='completed')


@pytest.fixture
def queue():
    """A fresh offline queue held in memory (no file is created)."""
    return OfflineQueue(':memory:')