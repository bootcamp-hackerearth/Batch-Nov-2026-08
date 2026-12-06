import sys
from pathlib import Path

# test file is in W3D5/S1-T44 -> go up two levels, then into W3D4/S1-T41
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "W3D4" / "S1-T41"))

import pytest
from bank import BankAccount, InsufficientFundsError, InvalidAmountError, main


@pytest.fixture
def account():
    return BankAccount(5000)


@pytest.fixture
def fake_input(monkeypatch):
    def _set(answers):
        it = iter(answers)
        monkeypatch.setattr("builtins.input", lambda _prompt="": next(it))
    return _set


def test_deposit_increases_balance(account):
    account.deposit(500)
    assert account.balance == 5500


def test_withdraw_decreases_balance(account):
    account.withdraw(1000)
    assert account.balance == 4000


@pytest.mark.parametrize("amount", [0, -1, -500.5])
def test_deposit_invalid_amount_raises(account, amount):
    with pytest.raises(InvalidAmountError, match="Deposit amount"):
        account.deposit(amount)
    assert account.balance == 5000


@pytest.mark.parametrize("amount", [0, -10])
def test_withdraw_invalid_amount_raises(account, amount):
    with pytest.raises(InvalidAmountError, match="Withdrawal amount"):
        account.withdraw(amount)


def test_insufficient_funds_raises(account):
    with pytest.raises(InsufficientFundsError, match="Insufficient funds"):
        account.withdraw(5000.01)
    assert account.balance == 5000


@pytest.mark.parametrize(
    "answer, expected_text, final_balance",
    [
        ("1000", "Transaction completed successfully.", "4000"),
        ("9999", "Insufficient funds!", "5000"),
        ("-5", "Withdrawal amount must be greater than zero", "5000"),
        ("abc", "Please enter a valid number.", "5000"),
    ],
)
def test_main_flow(fake_input, capsys, answer, expected_text, final_balance):
    fake_input([answer])
    main()
    out = capsys.readouterr().out
    assert expected_text in out
    assert f"Current Balance: {final_balance}" in out.splitlines()[-1]