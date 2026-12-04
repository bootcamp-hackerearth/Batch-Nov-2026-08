import pytest

from pos.domain.models import TransactionLine
from pos.domain.totals import calculate_line, calculate_totals


def test_t01_discount_and_tax(line):
    gross, discount, line_total, tax = calculate_line(line)
    assert gross == 236000          # 2360.00
    assert discount == 23600        # 236.00
    assert line_total == 212400     # 2124.00
    assert tax == 32400             # 324.00


def test_calculate_totals_single_line(line):
    totals = calculate_totals([line])
    assert totals["subtotal"] == 236000
    assert totals["discount_total"] == 23600
    assert totals["tax_total"] == 32400
    assert totals["grand_total"] == 212400
    assert totals["requires_approval"] is False


def test_calculate_totals_adds_up_lines():
    l1 = TransactionLine('a', 1, 'S1', 1, 10000, 0, 5)
    l2 = TransactionLine('a', 2, 'S2', 3, 5000, 0, 12)
    totals = calculate_totals([l1, l2])
    assert totals["subtotal"] == 25000
    assert totals["grand_total"] == 25000
    assert totals["tax_total"] == 476 + 1607


def test_tax_is_rounded_to_whole_paise():
    l = TransactionLine('a', 1, 'S1', 1, 1000, 0, 18)      # 1000 * 18 / 118 = 152.54
    assert calculate_line(l)[3] == 153


@pytest.mark.parametrize("pct, needs_approval", [(0, False), (10, False),
                                                 (11, True), (50, True)])
def test_requires_approval_for_big_discounts(pct, needs_approval):
    l = TransactionLine('a', 1, 'S1', 2, 118000, pct, 18)
    assert calculate_totals([l])["requires_approval"] is needs_approval