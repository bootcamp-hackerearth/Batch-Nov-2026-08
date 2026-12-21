import pytest

from pos.app.extensions import db
from pos.app.models import Inventory, StockAdjustment


def get_stock(app, store_id="STORE001", sku_id="SKU001"):

    with app.app_context():

        item = Inventory.query.filter_by(
            store_id=store_id,
            sku_id=sku_id
        ).first()

        return item.available_quantity if item else None


def test_stock_in_success(client, app, inventory):

    response = client.post(
        "/api/v1/inventory/stock-adjustments",
        json={
            "store_id": "STORE001",
            "sku_id": "SKU001",
            "adjustment_type": "IN",
            "quantity": 50,
            "reason": "New stock received",
            "adjusted_by": "Gokul"
        }
    )

    assert response.status_code == 200
    assert response.get_json()["available_quantity"] == 150
    assert get_stock(app) == 150


def test_stock_out_success(client, app, inventory):

    response = client.post(
        "/api/v1/inventory/stock-adjustments",
        json={
            "store_id": "STORE001",
            "sku_id": "SKU001",
            "adjustment_type": "OUT",
            "quantity": 30,
            "reason": "Damaged goods",
            "adjusted_by": "Gokul"
        }
    )

    assert response.status_code == 200
    assert response.get_json()["available_quantity"] == 70
    assert get_stock(app) == 70


def test_invalid_adjustment_type(client, app, inventory):

    response = client.post(
        "/api/v1/inventory/stock-adjustments",
        json={
            "store_id": "STORE001",
            "sku_id": "SKU001",
            "adjustment_type": "INVALID",
            "quantity": 10,
            "reason": "Testing",
            "adjusted_by": "Gokul"
        }
    )

    assert response.status_code == 400
    assert get_stock(app) == 100


@pytest.mark.parametrize("quantity", [0, -5])
def test_zero_and_negative_quantity(client, app, inventory, quantity):

    response = client.post(
        "/api/v1/inventory/stock-adjustments",
        json={
            "store_id": "STORE001",
            "sku_id": "SKU001",
            "adjustment_type": "IN",
            "quantity": quantity,
            "reason": "Testing quantity",
            "adjusted_by": "Gokul"
        }
    )

    assert response.status_code == 400
    assert get_stock(app) == 100


def test_insufficient_stock(client, app, inventory):

    response = client.post(
        "/api/v1/inventory/stock-adjustments",
        json={
            "store_id": "STORE001",
            "sku_id": "SKU001",
            "adjustment_type": "OUT",
            "quantity": 150,
            "reason": "Stock removal",
            "adjusted_by": "Gokul"
        }
    )

    assert response.status_code == 422
    assert get_stock(app) == 100


def test_non_existing_inventory(client, app):

    response = client.post(
        "/api/v1/inventory/stock-adjustments",
        json={
            "store_id": "STORE999",
            "sku_id": "SKU999",
            "adjustment_type": "IN",
            "quantity": 10,
            "reason": "Testing missing inventory",
            "adjusted_by": "Gokul"
        }
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    "missing_field",
    [
        "store_id",
        "sku_id",
        "adjustment_type",
        "quantity",
        "reason",
        "adjusted_by"
    ]
)
def test_missing_required_fields(client, app, inventory, missing_field):

    data = {
        "store_id": "STORE001",
        "sku_id": "SKU001",
        "adjustment_type": "IN",
        "quantity": 10,
        "reason": "Testing missing field",
        "adjusted_by": "Gokul"
    }

    data.pop(missing_field)

    response = client.post(
        "/api/v1/inventory/stock-adjustments",
        json=data
    )

    assert response.status_code == 400
    assert get_stock(app) == 100


def test_successful_adjustment_creates_history(client, app, inventory):

    response = client.post(
        "/api/v1/inventory/stock-adjustments",
        json={
            "store_id": "STORE001",
            "sku_id": "SKU001",
            "adjustment_type": "IN",
            "quantity": 20,
            "reason": "Received delivery",
            "adjusted_by": "Gokul"
        }
    )

    assert response.status_code == 200

    with app.app_context():

        adjustment = StockAdjustment.query.filter_by(
            adjustment_type="IN",
            quantity=20
        ).first()

        assert adjustment is not None
        assert adjustment.reason == "Received delivery"
        assert adjustment.adjusted_by == "Gokul"


def test_failed_adjustment_does_not_create_history(client, app, inventory):

    response = client.post(
        "/api/v1/inventory/stock-adjustments",
        json={
            "store_id": "STORE001",
            "sku_id": "SKU001",
            "adjustment_type": "OUT",
            "quantity": 150,
            "reason": "Insufficient stock test",
            "adjusted_by": "Gokul"
        }
    )

    assert response.status_code == 422
    assert get_stock(app) == 100

    with app.app_context():
        assert StockAdjustment.query.count() == 0