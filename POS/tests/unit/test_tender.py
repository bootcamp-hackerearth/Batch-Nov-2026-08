import pytest
from types import SimpleNamespace

from pos.domain.tender import validate_tenders
from pos.domain.models import Tender


def make_tender(method, amount, reference=None, gateway_token=None, seq=1):
    return Tender(
        txn_id="T001",
        seq=seq,
        method=method,
        amount=amount,
        reference=reference,
        gateway_token=gateway_token
    )


def test_valid_cash_payment():
    tenders = [make_tender("cash", 10000)]

    result = validate_tenders(tenders, 10000)

    assert result == {
        "total_tenders": 10000,
        "change": 0,
        "grand_total": 10000
    }


def test_valid_card_payment():
    tenders = [make_tender("card", 10000, gateway_token="token123")]

    result = validate_tenders(tenders, 10000)

    assert result["total_tenders"] == 10000
    assert result["change"] == 0


def test_valid_upi_payment():
    tenders = [make_tender("upi", 10000, reference="UPI123")]

    result = validate_tenders(tenders, 10000)

    assert result["total_tenders"] == 10000

def test_invalid_tender_method():
    tenders = [SimpleNamespace(
        method="cheque",
        amount=10000,
        reference=None,
        gateway_token=None
    )]

    with pytest.raises(ValueError, match="Invalid tender method"):
        validate_tenders(tenders, 10000)


def test_tender_amount_must_be_integer():
    tenders = [SimpleNamespace(
        method="cash",
        amount=100.5,
        reference=None,
        gateway_token=None
    )]

    with pytest.raises(ValueError, match="Tender amount must be an integer"):
        validate_tenders(tenders, 10000)


def test_tender_amount_cannot_be_boolean():
    tenders = [SimpleNamespace(
        method="cash",
        amount=True,
        reference=None,
        gateway_token=None
    )]

    with pytest.raises(ValueError, match="Tender amount must be an integer"):
        validate_tenders(tenders, 10000)


def test_tender_amount_must_be_positive():
    tenders = [SimpleNamespace(
        method="cash",
        amount=0,
        reference=None,
        gateway_token=None
    )]

    with pytest.raises(ValueError, match="Tender amount must be greater than zero"):
        validate_tenders(tenders, 10000)


def test_card_requires_gateway_token():
    tenders = [SimpleNamespace(
        method="card",
        amount=10000,
        reference=None,
        gateway_token=None
    )]

    with pytest.raises(ValueError, match="Card gateway token is required"):
        validate_tenders(tenders, 10000)


def test_empty_tenders():
    with pytest.raises(ValueError, match="At least one tender is required"):
        validate_tenders([], 10000)


def test_grand_total_must_be_integer():
    tenders = [make_tender("cash", 10000)]

    with pytest.raises(ValueError, match="Grand total must be an integer"):
        validate_tenders(tenders, 100.5)


def test_grand_total_must_be_positive():
    tenders = [make_tender("cash", 10000)]

    with pytest.raises(ValueError, match="Grand total must be greater than zero"):
        validate_tenders(tenders, 0)


def test_card_requires_gateway_token():
    tenders = [SimpleNamespace(
        method="card",
        amount=10000,
        reference=None,
        gateway_token=None
    )]

    with pytest.raises(ValueError, match="Card gateway token is required"):
        validate_tenders(tenders, 10000)


def test_upi_requires_reference():
    tenders = [make_tender("upi", 10000)]

    with pytest.raises(ValueError, match="Payment reference is required"):
        validate_tenders(tenders, 10000)


def test_gift_card_requires_reference():
    tenders = [make_tender("gift_card", 10000)]

    with pytest.raises(ValueError, match="Payment reference is required"):
        validate_tenders(tenders, 10000)


def test_gift_card_insufficient_balance():
    tenders = [make_tender("gift_card", 10000, reference="GC001")]

    with pytest.raises(ValueError, match="Insufficient gift card balance"):
        validate_tenders(
            tenders,
            10000,
            gift_card_balances={"GC001": 5000}
        )


def test_valid_gift_card_payment():
    tenders = [make_tender("gift_card", 5000, reference="GC001")]

    result = validate_tenders(
        tenders,
        5000,
        gift_card_balances={"GC001": 10000}
    )

    assert result["total_tenders"] == 5000
    assert result["change"] == 0


def test_tender_short():
    tenders = [make_tender("cash", 5000)]

    with pytest.raises(ValueError, match="tender short"):
        validate_tenders(tenders, 10000)


def test_cash_change_calculation():
    tenders = [make_tender("cash", 12000)]

    result = validate_tenders(tenders, 10000)

    assert result["total_tenders"] == 12000
    assert result["change"] == 2000


def test_split_payment():
    tenders = [
        make_tender("cash", 4000),
        make_tender("upi", 6000, reference="UPI123")
    ]

    result = validate_tenders(tenders, 10000)

    assert result["total_tenders"] == 10000
    assert result["change"] == 0


def test_cash_and_card_payment_with_change():
    tenders = [
        make_tender("cash", 7000),
        make_tender("card", 5000, gateway_token="token123")
    ]

    result = validate_tenders(tenders, 10000)

    assert result["total_tenders"] == 12000
    assert result["change"] == 2000