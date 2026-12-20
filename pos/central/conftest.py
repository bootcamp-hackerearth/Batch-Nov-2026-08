
import pytest

from pos.central import create_app
from pos.central.config import Config
from pos.central.extensions import db


@pytest.fixture
def app(monkeypatch):
    # Use an isolated in-memory SQLite database.
    monkeypatch.setattr(
        Config,
        "SQLALCHEMY_DATABASE_URI",
        "sqlite:///:memory:"
    )

    # Test manager PIN.
    monkeypatch.setattr(
        Config,
        "MANAGER_PIN",
        "123456"
    )

    app = create_app()
    app.config.update(TESTING=True)

    with app.app_context():
        db.create_all()

        yield app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()
