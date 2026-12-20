
from flask import Flask
from flask_cors import CORS

from pos.central.config import Config
from pos.central.extensions import db, migrate

from pos.central.routes.sync_routes import sync_bp
from pos.central.routes.no_receipt_return_routes import (
    no_receipt_return_bp
)
from pos.central.routes.reconciliation_routes import (
    reconciliation_bp
)


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)
    CORS(
    app,
    resources={
        r"/api/*": {
            "origins": [
                "http://localhost:3000",
                "http://127.0.0.1:3000"
            ]
        }
    }
    )

    db.init_app(app)
    migrate.init_app(app, db)

    from pos.central import models
    from pos.central.routes.transaction_routes import transaction_bp

    app.register_blueprint(transaction_bp)
    app.register_blueprint(no_receipt_return_bp)
    app.register_blueprint(sync_bp)
    app.register_blueprint(reconciliation_bp)

    @app.get("/api/v1/health")
    def health():
        return {"message": "POS Central API is running"}, 200

    return app
