from decimal import Decimal

from pos.central.extensions import db
from pos.central.models import Product


PRODUCTS_URL = "/api/v1/products"


def test_get_products_success(client):
    response = client.get(PRODUCTS_URL)

    assert response.status_code == 200
    assert response.is_json
    assert isinstance(response.json, list)


def test_get_products_contains_active_products(client):
    response = client.get(PRODUCTS_URL)

    assert response.status_code == 200

    sku_ids = [
        product["sku_id"]
        for product in response.json
    ]

    assert "SKU001" in sku_ids
    assert "SKU002" in sku_ids


def test_get_products_sorted_by_product_name(client):
    response = client.get(PRODUCTS_URL)

    assert response.status_code == 200

    names = [
        product["product_name"]
        for product in response.json
    ]

    assert names == sorted(names)


def test_get_products_excludes_inactive_products(app, client):
    with app.app_context():
        inactive_product = Product(
            sku_id="SKU_INACTIVE",
            product_name="Inactive Product",
            unit_price=Decimal("50.00"),
            tax_rate=5,
            is_active=False
        )

        db.session.add(inactive_product)
        db.session.commit()

    response = client.get(PRODUCTS_URL)

    assert response.status_code == 200

    sku_ids = [
        product["sku_id"]
        for product in response.json
    ]

    assert "SKU_INACTIVE" not in sku_ids


def test_get_product_success(client):
    response = client.get(
        f"{PRODUCTS_URL}/SKU001"
    )

    assert response.status_code == 200
    assert response.json["sku_id"] == "SKU001"
    assert response.json["product_name"] == "Test Product 1"
    assert response.json["unit_price"] == "100.00"
    assert response.json["tax_rate"] == 5
    assert response.json["is_active"] is True


def test_get_second_product_success(client):
    response = client.get(
        f"{PRODUCTS_URL}/SKU002"
    )

    assert response.status_code == 200
    assert response.json["sku_id"] == "SKU002"
    assert response.json["unit_price"] == "200.00"
    assert response.json["tax_rate"] == 12


def test_get_missing_product(client):
    response = client.get(
        f"{PRODUCTS_URL}/UNKNOWN_SKU"
    )

    assert response.status_code == 404
    assert response.json["error"] == "Product not found"


def test_get_inactive_product_returns_404(app, client):
    with app.app_context():
        inactive_product = Product(
            sku_id="SKU_INACTIVE",
            product_name="Inactive Product",
            unit_price=Decimal("50.00"),
            tax_rate=5,
            is_active=False
        )

        db.session.add(inactive_product)
        db.session.commit()

    response = client.get(
        f"{PRODUCTS_URL}/SKU_INACTIVE"
    )

    assert response.status_code == 404
    assert response.json["error"] == "Product not found"


def test_product_response_contains_expected_fields(client):
    response = client.get(
        f"{PRODUCTS_URL}/SKU001"
    )

    assert response.status_code == 200

    expected_fields = {
        "sku_id",
        "product_name",
        "unit_price",
        "tax_rate",
        "is_active"
    }

    assert set(response.json.keys()) == expected_fields
