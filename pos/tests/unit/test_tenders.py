
import pytest

from pos.domain.models import Tender
from pos.domain.tenders import validate_tenders


def test_exact_cash_payment():
    tenders = [
        Tender("TXN005", 1, "card", 10000, "gateway_token_456")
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
        Tender("TXN003", 1, "card", 6000, "gateway_token_123"),
        Tender("TXN003", 2, "cash", 4000),
    ]

    result = validate_tenders(10000, tenders)

    assert result["sum_tenders"] == 10000
    assert result["change"] == 0
    assert result["valid"] is True


def test_reject_insufficient_tender():
    tenders = [
        Tender("TXN004", 1, "cash", 8000)
    ]

    with pytest.raises(ValueError, match="tendershort"):
        validate_tenders(10000, tenders)


def test_exact_card_payment():
    tenders = [
        Tender("TXN005", 1, "card", 10000, "gateway_token_456")
    ]

    result = validate_tenders(10000, tenders)

    assert result["sum_tenders"] == 10000
    assert result["change"] == 0
    assert result["valid"] is True
def test_multiple_non_cash_tenders():
    tenders = [
    Tender("TXN006", 1, "card", 4000, "gateway_token_123"),
    Tender("TXN006", 2, "upi", 3000, "upi_ref_123"),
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

def test_valid_gift_card_payment():
    tenders = [
        Tender("TXN008", 1, "gift_card", 5000, "GC001")
    ]

    result = validate_tenders(
        5000,
        tenders,
        gift_card_balances={"GC001": 10000},
    )

    assert result["valid"] is True
    assert result["change"] == 0


def test_reject_insufficient_gift_card_balance():
    tenders = [
        Tender("TXN009", 1, "gift_card", 8000, "GC002")
    ]

    with pytest.raises(ValueError, match="Insufficient gift card"):
        validate_tenders(
            8000,
            tenders,
            gift_card_balances={"GC002": 5000},
        )


def test_reject_unknown_gift_card():
    tenders = [
        Tender("TXN010", 1, "gift_card", 2000, "GC999")
    ]

    with pytest.raises(ValueError, match="Gift card not found"):
        validate_tenders(
            2000,
            tenders,
            gift_card_balances={"GC001": 5000},
        )


def test_reject_card_without_gateway_token():
    tenders = [
        Tender("TXN011", 1, "card", 5000)
    ]

    with pytest.raises(ValueError, match="card payment requires"):
        validate_tenders(5000, tenders)


def test_reject_upi_without_gateway_reference():
    tenders = [
        Tender("TXN012", 1, "upi", 5000)
    ]

    with pytest.raises(ValueError, match="upi payment requires"):
        validate_tenders(5000, tenders)


def test_reject_unsupported_payment_method():
    tenders = [
        Tender("TXN013", 1, "cheque", 5000)
    ]

    with pytest.raises(ValueError, match="Unsupported payment"):
        validate_tenders(5000, tenders)
