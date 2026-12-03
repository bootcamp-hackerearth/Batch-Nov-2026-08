import pytest

from bank import (
    withdraw,
    InvalidAmountError,
    InsufficientFundsError
)


def test_invalid_amount():
    with pytest.raises(InvalidAmountError):
        withdraw(-100, 5000)


def test_insufficient_balance():
    with pytest.raises(InsufficientFundsError):
        withdraw(6000, 5000)


def test_successful_withdrawal():
    result = withdraw(1000, 5000)

    assert result == 4000