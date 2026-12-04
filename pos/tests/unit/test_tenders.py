import pytest

from pos.domain.models import make_tender
from pos.domain.tenders import check_tender_details, validate_tenders


def tender(method, amount, reference=None):
    return make_tender('a', 1, method, amount, reference)


def test_t02_tender_short():
    result = validate_tenders([tender('cash', 200000)], 212400)
    assert result == {"valid": False, "error": "tender short", "change": 0}


def test_exact_cash_has_no_change():
    result = validate_tenders([tender('cash', 212400)], 212400)
    assert result == {"valid": True, "error": None, "change": 0}


def test_cash_overpayment_gives_change():
    result = validate_tenders([tender('cash', 250000)], 212400)
    assert result["valid"] is True
    assert result["change"] == 37600


def test_split_payment_change_comes_from_cash():
    tenders = [make_tender('a', 1, 'card', 100000, 'tok'), make_tender('a', 2, 'cash', 150000)]
    result = validate_tenders(tenders, 212400)
    assert result["valid"] is True
    assert result["change"] == 37600


def test_card_overpayment_is_rejected():
    result = validate_tenders([tender('card', 120000, 'tok')], 100000)
    assert result["valid"] is False
    assert result["error"] == "tender does not match total"


def test_invalid_tender_stops_validation():
    result = validate_tenders([tender('cheque', 100)], 100)
    assert result["valid"] is False
    assert result["error"] == "method not allowed"


@pytest.mark.parametrize("method, amount, ref, balance, expected", [
    ("cash", 100, None, None, None),
    ("card", 100, "tok_123", None, None),
    ("card", 100, "4111111111111111", None, "full card number not allowed"),
    ("card", 100, "4111-1111-1111-1111", None, "full card number not allowed"),
    ("card", 100, None, None, "reference required"),
    ("upi", 100, "gw-1", None, None),
    ("gift_card", 100, "1234", None, "gift card balance check required"),
    ("gift_card", 100, "1234", 50, "insufficient gift card balance"),
    ("gift_card", 100, "1234", 100, None),
    ("cheque", 100, None, None, "method not allowed"),
    ("cash", -200, None, None, "amount must be a positive whole number of paise"),
    ("cash", 10.5, None, None, "amount must be a positive whole number of paise"),
])
def test_check_tender_details(method, amount, ref, balance, expected):
    assert check_tender_details([tender(method, amount, ref)], balance) == expected