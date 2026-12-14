import pytest

class InvalidAmounterror(Exception):
    pass
def apply_discount(price, pct):
    if price <0 or not (0<=pct<=100):
        raise InvalidAmounterror("invalid price or discount")
    return price-round(price*pct/100)


@pytest.fixture
def sample_price():
    return 1000


@pytest.mark.parametrize("pct, expected", [(0,1000),(10,900),(50,500)])
def test_applydiscount(sample_price,pct, expected):
    assert apply_discount(sample_price, pct)==expected





def test_apply_discount_raises():
    with pytest.raises(InvalidAmounterror):
        apply_discount(1000,101)