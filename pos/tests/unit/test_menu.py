
from pos.till.menu import get_menu_choice


def test_get_menu_choice_valid(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "1")

    assert get_menu_choice() == "1"


def test_get_menu_choice_invalid_then_valid(monkeypatch):
    choices = iter(["9", "2"])
    monkeypatch.setattr("builtins.input", lambda _: next(choices))

    assert get_menu_choice() == "2"
