import sys
from pathlib import Path

# test file is in W3D5/S1-T44 -> go up two levels, then into W3D4/S1-T41
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "W3D4" / "S1-T41"))


import pytest

from calculator import calculator, main

@pytest.fixture
def fake_input(monkeypatch):
    """Feed scripted answers to input(): fake_input(["6", "3", "/"])."""
    def _set(answers):
        it = iter(answers)
        monkeypatch.setattr("builtins.input", lambda _prompt="": next(it))
    return _set


@pytest.mark.parametrize(
    "a, b, op, expected",
    [
        (2, 3, "+", 5),
        (5, 3, "-", 2),
        (4, 3, "*", 12),
        (10, 4, "/", 2.5),
        (-2, -3, "*", 6),
        (0, 5, "+", 5),
        (1.5, 1.5, "+", 3.0),
    ],
)
def test_calculator_operations(a, b, op, expected):
    assert calculator(a, b, op) == expected


def test_divide_by_zero_raises():
    with pytest.raises(ZeroDivisionError, match="Cannot divide by zero"):
        calculator(5, 0, "/")


@pytest.mark.parametrize("bad_op", ["%", "", "x", "++"])
def test_invalid_operator_raises(bad_op):
    with pytest.raises(ValueError, match="Invalid operator"):
        calculator(1, 2, bad_op)


def test_main_success(fake_input, capsys):
    fake_input(["6", "3", "/"])
    main()
    out = capsys.readouterr().out
    assert "Result: 2.0" in out
    assert "Calculator closed." in out


@pytest.mark.parametrize(
    "answers, message",
    [
        (["abc", "2", "+"], "could not convert"),
        (["1", "0", "/"], "Cannot divide by zero"),
        (["1", "2", "%"], "Invalid operator"),
    ],
)
def test_main_handles_errors(fake_input, capsys, answers, message):
    fake_input(answers)
    main()
    out = capsys.readouterr().out
    assert message in out
    assert "Calculator closed." in out  # finally always runs