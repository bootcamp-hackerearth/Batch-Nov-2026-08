import pytest

from pos.app import create_app
from pos.app.config import Config
from pos.app.extensions import db
from pos.app.models import Inventory


@pytest.fixture
def app(monkeypatch):

    monkeypatch.setattr(
        Config,
        "SQLALCHEMY_DATABASE_URI",
        "sqlite://"
    )

    app = create_app()
    app.config["TESTING"] = True

    with app.app_context():
        db.create_all()

    yield app

    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def inventory(app):

    with app.app_context():

        item = Inventory(
            store_id="STORE001",
            sku_id="SKU001",
            available_quantity=100
        )

        db.session.add(item)
        db.session.commit()

        return {
            "store_id": "STORE001",
            "sku_id": "SKU001",
            "available_quantity": 100
        }