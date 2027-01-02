import pytest

from pos.central import create_app
from pos.central.config import Config
from pos.central.extensions import db
from pos.central.models.product import Product


@pytest.fixture
def app(monkeypatch):

    monkeypatch.setattr(
        Config,
        "SQLALCHEMY_DATABASE_URI",
        "sqlite:///:memory:"
    )

    monkeypatch.setattr(
        Config,
        "MANAGER_PIN",
        "123456"
    )

    app = create_app()

    app.config.update(
        TESTING=True
    )

    with app.app_context():

        # Create all database tables
        db.create_all()

        # Insert test products
        test_products = [
            Product(
                sku_id="SKU001",
                product_name="Test Product 1",
                unit_price=100.00,
                tax_rate=5,
                is_active=True
            ),
            Product(
                sku_id="SKU002",
                product_name="Test Product 2",
                unit_price=200.00,
                tax_rate=12,
                is_active=True
            )
        ]

        db.session.add_all(test_products)
        db.session.commit()

        yield app

        # Clean up test database
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):

    return app.test_client()
