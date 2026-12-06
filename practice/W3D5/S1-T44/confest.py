import pytest

import cli_data
from bank import BankAccount


@pytest.fixture
def fake_input(monkeypatch):
    """Feed scripted answers to input(): fake_input(["6", "3", "/"])."""
    def _set(answers):
        it = iter(answers)
        monkeypatch.setattr("builtins.input", lambda _prompt="": next(it))
    return _set


@pytest.fixture
def data_file(tmp_path, monkeypatch):
    """Point cli_data at a temp file so the real data.json is never touched."""
    path = tmp_path / "data.json"
    monkeypatch.setattr(cli_data, "FILE_PATH", path)
    return path


@pytest.fixture
def account():
    """A fresh BankAccount with a balance of 5000."""
    return BankAccount(5000)