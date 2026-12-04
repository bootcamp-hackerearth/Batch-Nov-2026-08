from pos.till.product_loader import load_products
from decimal import Decimal


def test_load_products():
    products = load_products()

    assert len(products) == 5
    assert "SKU001" in products
    assert products["SKU001"]["product_name"] == "Rice"
    assert products["SKU001"]["price"] == 6000
    assert products["SKU001"]["stock_quantity"] == 100
    assert products["SKU001"]["tax_rate"] == Decimal("5")


def test_all_product_prices_are_in_paise():
    products = load_products()

    assert products["SKU002"]["price"] == 4500
    assert products["SKU003"]["price"] == 3000
    assert products["SKU004"]["price"] == 4000
    assert products["SKU005"]["price"] == 15000