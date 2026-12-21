from flask import Flask

from .config import Config
from .extensions import db, migrate


def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    
    # Import models so SQLAlchemy and Alembic can detect them
    from .models import Inventory, StockAdjustment


    from .routes.inventory_routes import inventory_bp
    app.register_blueprint(inventory_bp)
    return app