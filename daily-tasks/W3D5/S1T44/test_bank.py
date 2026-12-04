import pytest
from bank import (
    BankAccount,
    InsufficientFundsError,
    InvalidAmountError,
)


def test_successful_deposit():
    account = BankAccount(1000)
    account.deposit(500)
    assert account.balance == 1500


def test_successful_withdrawal():
    account = BankAccount(1000)
    account.withdraw(200)
    assert account.balance == 800


def test_insufficient_funds():
    account = BankAccount(500)

    with pytest.raises(InsufficientFundsError):
        account.withdraw(1000)


@pytest.mark.parametrize("amount", [0, -100])
def test_invalid_deposit(amount):
    account = BankAccount(1000)

    with pytest.raises(InvalidAmountError):
        account.deposit(amount)


@pytest.mark.parametrize("amount", [0, -50])
def test_invalid_withdrawal(amount):
    account = BankAccount(1000)

    with pytest.raises(InvalidAmountError):
        account.withdraw(amount)