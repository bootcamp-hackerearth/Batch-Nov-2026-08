import pytest
from decimal import Decimal
from pos.domain.money import format_paise, is_paise,paise_to_decimal, decimal_to_paise
from pos.domain.models import (Transaction, TransactionLine, ApprovalLog, ReturnLine,
                               Tender, CardTender, ReferenceTender, make_tender)


@pytest.mark.parametrize("paise, text", [(118000, "1180.00"), (5, "0.05"),
                                         (0, "0.00"), (-250, "-2.50")])
def test_format_paise(paise, text):
    assert format_paise(paise) == text


@pytest.mark.parametrize("value, expected", [(100, True), (0, True), (10.5, False),
                                             ("100", False), (True, False)])
def test_is_paise(value, expected):
    assert is_paise(value) is expected


def test_transaction_equal_by_txn_id():
    a = Transaction('a', 'S001', 'T01', 'C01', '2026-12-03')
    b = Transaction('a', 'S001', 'T02', 'C09', '2026-12-03')   # same txn_id
    c = Transaction('c', 'S001', 'T01', 'C01', '2026-12-03')
    assert a == b
    assert a != c
    assert len({a, b, c}) == 2                                  # __hash__ matches __eq__


def test_transaction_repr_and_str():
    t = Transaction('a', 'S001', 'T01', 'C01', '2026-12-03', grand_total=212400)
    assert repr(t) == "Transaction(txn_id='a', status='open', grand_total=212400)"
    assert str(t) == "Transaction a | open | total 2124.00"


def test_other_models_str():
    assert str(TransactionLine('a', 1, 'SKU001', 2, 118000, 10, 18)) == "Line 1: SKU001 x2 @ 1180.00"
    assert str(ApprovalLog('id', 'a', 'void', 'M01')) == "void on a approved by M01"
    assert str(ReturnLine('r1', 'a', 1, 1, 106200)) == "Return r1: line 1 x1 refund 1062.00"


def test_tender_inheritance_chain():
    card = make_tender('a', 1, 'card', 100, 'tok')
    assert isinstance(card, CardTender)
    assert isinstance(card, ReferenceTender)
    assert isinstance(card, Tender)


@pytest.mark.parametrize("method", ["cash", "card", "upi", "gift_card"])
def test_make_tender_sets_method(method):
    assert make_tender('a', 1, method, 100, 'tok').method == method


def test_unknown_method_gives_plain_tender():
    assert type(make_tender('a', 1, 'cheque', 100)) is Tender

@pytest.mark.parametrize("paise, value", [(212400, Decimal("2124.00")),
                                          (5, Decimal("0.05")), (0, Decimal("0.00"))])
def test_paise_to_decimal(paise, value):
    result = paise_to_decimal(paise)
    assert result == value
    assert result.as_tuple().exponent == -2          # always 2 decimals


@pytest.mark.parametrize("paise", [0, 5, 212400, 99999999])
def test_decimal_round_trip(paise):
    assert decimal_to_paise(paise_to_decimal(paise)) == paise