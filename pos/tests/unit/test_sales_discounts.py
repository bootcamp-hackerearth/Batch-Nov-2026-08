import pytest

from pos.domain.models import TransactionLine, make_tender
from pos.domain.sales import create_sale
from pos.domain.discounts import check_discounts


def sale(lines, tenders, **kwargs):
    return create_sale('a', 'S001', 'T01', 'C01', '2026-12-03', lines, tenders, **kwargs)


def cash(amount):
    return [make_tender('a', 1, 'cash', amount)]


def test_create_sale_ok(line):
    result = sale([line], cash(212400))
    txn = result["transaction"]
    assert result["valid"] is True
    assert txn.status == "completed"
    assert txn.subtotal == 236000
    assert txn.grand_total == 212400
    assert txn.tax_total == 32400
    assert txn.offline is False
    assert result["approval"] is None


def test_sale_needs_a_line():
    assert sale([], cash(100))["error"] == "a sale needs at least one line"


def test_sale_needs_a_tender(line):
    assert sale([line], [])["error"] == "a sale needs at least one tender"


def test_qty_below_one_is_refused():
    bad = TransactionLine('a', 1, 'SKU001', 0, 118000, 0, 18)
    assert sale([bad], cash(0))["error"] == "qty must be 1 or more"


def test_float_price_is_refused():           # R-06
    bad = TransactionLine('a', 1, 'SKU001', 1, 1180.0, 0, 18)
    assert sale([bad], cash(118000))["error"] == "unit_price must be whole paise (integer)"


def test_t02_short_tender_creates_no_transaction(line):
    result = sale([line], cash(200000))
    assert result["valid"] is False
    assert result["error"] == "tender short"
    assert result["transaction"] is None


def test_big_discount_needs_a_manager():     # R-01
    big = TransactionLine('a', 1, 'SKU001', 2, 118000, 12, 18)    # total 207680
    result = sale([big], cash(207680))
    assert result["valid"] is False
    assert result["error"] == "manager approval required"


def test_big_discount_with_manager_is_approved():
    big = TransactionLine('a', 1, 'SKU001', 2, 118000, 12, 18)
    result = sale([big], cash(207680), manager_id='M01', manager_pin='1234',
                  reason_code='price_match')
    assert result["valid"] is True
    assert result["approval"].action == "discount_override"
    assert result["approval"].manager_id == "M01"


@pytest.mark.parametrize("pct, needs_manager", [(0, False), (10, False), (11, True), (50, True)])
def test_check_discounts_limits(pct, needs_manager):
    l = TransactionLine('a', 1, 'SKU001', 2, 118000, pct, 18)
    result = check_discounts('a', [l])
    assert result["allowed"] is (not needs_manager)
    if needs_manager:
        assert result["error"] == "manager approval required"


@pytest.mark.parametrize("reason", ["price_match", "damaged", "loyalty_goodwill", "other"])
def test_valid_reason_codes(reason):
    l = TransactionLine('a', 1, 'SKU001', 2, 118000, 12, 18)
    result = check_discounts('a', [l], 'M01', '1234', reason)
    assert result["allowed"] is True
    assert result["approval"].reason_code == reason


def test_invalid_reason_code():
    l = TransactionLine('a', 1, 'SKU001', 2, 118000, 12, 18)
    assert check_discounts('a', [l], 'M01', '1234', 'because')["error"] == "invalid reason code"


@pytest.mark.parametrize("manager_id, pin", [(None, '1234'), ('M01', None), (None, None)])
def test_missing_manager_details(manager_id, pin):
    l = TransactionLine('a', 1, 'SKU001', 2, 118000, 12, 18)
    result = check_discounts('a', [l], manager_id, pin, 'price_match')
    assert result["error"] == "manager approval required"