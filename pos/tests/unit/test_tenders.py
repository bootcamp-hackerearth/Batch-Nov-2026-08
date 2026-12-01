
import pytest

from pos.domain.models import Tender
from pos.domain.tenders import validate_tenders


def test_exact_cash_payment():
    tenders = [
        Tender("TXN001", 1, "cash", 10000)
    ]

    result = validate_tenders(10000, tenders)

    assert result["sum_tenders"] == 10000
    assert result["change"] == 0
    assert result["valid"] is True


def test_cash_payment_with_change():
    tenders = [
        Tender("TXN002", 1, "cash", 12000)
    ]

    result = validate_tenders(10000, tenders)

    assert result["sum_tenders"] == 12000
    assert result["cash_due"] == 10000
    assert result["change"] == 2000


def test_mixed_cash_and_card_payment():
    tenders = [
        Tender("TXN003", 1, "card", 6000),
        Tender("TXN003", 2, "cash", 5000),
    ]

    result = validate_tenders(10000, tenders)

    assert result["sum_tenders"] == 11000
    assert result["cash_due"] == 4000
    assert result["change"] == 1000


def test_reject_insufficient_tender():
    tenders = [
        Tender("TXN004", 1, "cash", 8000)
    ]

    with pytest.raises(ValueError, match="tendershort"):
        validate_tenders(10000, tenders)


def test_exact_card_payment():
    tenders = [
        Tender("TXN005", 1, "card", 10000)
    ]

    result = validate_tenders(10000, tenders)

    assert result["change"] == 0
    assert result["valid"] is True
def test_multiple_non_cash_tenders():
    tenders = [
        Tender("TXN006", 1, "card", 4000),
        Tender("TXN006", 2, "upi", 3000),
        Tender("TXN006", 3, "cash", 3000),
    ]

    result = validate_tenders(10000, tenders)

    assert result["sum_tenders"] == 10000
    assert result["cash_due"] == 3000
    assert result["change"] == 0
    assert result["valid"] is True


def test_tender_list_is_not_modified():
    tenders = [
        Tender("TXN007", 1, "cash", 12000)
    ]

    original_tenders = tenders.copy()

    validate_tenders(10000, tenders)

    assert tenders == original_tenders