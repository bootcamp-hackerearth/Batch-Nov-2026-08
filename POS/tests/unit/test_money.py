
import pytest
from pos.domain.money import format_money


def test_format_whole_rupees():
    assert format_money(10000) == "100.00"


def test_format_rupees_and_paise():
    assert format_money(10550) == "105.50"


def test_format_small_amount():
    assert format_money(99) == "0.99"


def test_format_zero():
    assert format_money(0) == "0.00"


def test_negative_amount():
    assert format_money(-1050) == "-10.50"


def test_reject_float():
    with pytest.raises(ValueError):
        format_money(100.50)
