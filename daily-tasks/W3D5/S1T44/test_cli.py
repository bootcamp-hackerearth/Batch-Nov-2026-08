import pytest
from calculator import calculate
from cli import main


@pytest.fixture
def calculator_inputs():
    """Provides sample input values for the CLI."""
    return iter(["10", "+", "5"])


@pytest.mark.parametrize(
    "a, b, operator, expected",
    [
        (10, 5, "+", 15),
        (10, 5, "-", 5),
        (10, 5, "*", 50),
        (10, 5, "/", 2),
    ],
)
def test_calculate(a, b, operator, expected):
    assert calculate(a, b, operator) == expected


def test_cli_output(calculator_inputs, monkeypatch, capsys):
    monkeypatch.setattr(
        "builtins.input",
        lambda prompt: next(calculator_inputs)
    )

    main()

    captured = capsys.readouterr()
    assert "Result: 15.0" in captured.out