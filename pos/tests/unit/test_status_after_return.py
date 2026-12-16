import pytest

from pos.domain.models import ReturnLine, TransactionLine
from pos.domain.returns import status_after_return

SOLD = [TransactionLine('a', 1, 'SKU001', 2, 118000, 10, 18),
        TransactionLine('a', 2, 'SKU002', 1, 9900, 0, 12)]


def returned(*pairs):
    return [ReturnLine('r1', 'a', line_no, qty, 0) for line_no, qty in pairs]


@pytest.mark.parametrize("already, now, status", [
    ({}, [(1, 1)], "partially_returned"),                  # 1 of 2 on line 1
    ({}, [(2, 1)], "partially_returned"),                  # only line 2
    ({}, [(1, 2)], "partially_returned"),                  # line 2 still untouched
    ({}, [(1, 2), (2, 1)], "returned"),                    # everything at once
    ({1: 1}, [(1, 1), (2, 1)], "returned"),                # the rest of it
    ({1: 2}, [(2, 1)], "returned"),                        # the last line
    ({1: 1}, [(1, 1)], "partially_returned"),              # line 2 never came back
])
def test_status_after_return(already, now, status):
    assert status_after_return(SOLD, already, returned(*now)) == status