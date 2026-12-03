import pytest
from cli import calculate_total


# Fixture
@pytest.fixture
def tax():
    return 50


# Parametrized test
@pytest.mark.parametrize("amount, expected", [
    (100, 150),
    (200, 250),
    (300, 350)
])
def test_calculate_total(amount, expected, tax):
    assert calculate_total(amount, tax) == expected