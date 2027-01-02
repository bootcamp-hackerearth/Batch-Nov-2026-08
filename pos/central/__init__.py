
from flask import Flask, send_from_directory
from flask_cors import CORS
import os
from pos.central.extensions import db, migrate, jwt
from pos.central.routes.auth_routes import auth_bp
from pos.central.services.jwt_service import is_token_revoked
from pos.central.config import Config


from pos.central.routes.sync_routes import sync_bp
from pos.central.routes.no_receipt_return_routes import (
    no_receipt_return_bp
)
from pos.central.routes.reconciliation_routes import (
    reconciliation_bp
)
from pos.central.routes.dashboard_routes import dashboard_bp
from pos.central.routes.product_routes import product_bp
import os

import os

FRONTEND_DIR = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "..",
        "..",
        "sprint-3",
        "pos",
        "frontend"
    )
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
                "http://127.0.0.1:3000",
                "http://localhost:5500",
                "http://127.0.0.1:5500",
                "http://localhost:5501",
                "http://127.0.0.1:5501"
            ],
            "methods": [
                "GET",
                "POST",
                "PUT",
                "PATCH",
                "DELETE",
                "OPTIONS"
            ],
            "allow_headers": [
                "Content-Type",
                "Authorization"
            ]
        }
    }
)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    jwt.token_in_blocklist_loader(is_token_revoked)

    from pos.central import models
    from pos.central.routes.transaction_routes import transaction_bp

    # Register API routes
    app.register_blueprint(transaction_bp)
    app.register_blueprint(no_receipt_return_bp)
    app.register_blueprint(sync_bp)
    app.register_blueprint(reconciliation_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(product_bp) 
    app.register_blueprint(auth_bp)

    # Health API
    @app.get("/api/v1/health")
    def health():
        return {"message": "POS Central API is running"}, 200

    # Serve frontend dashboard
    @app.get("/")
    def home():
        return send_from_directory(FRONTEND_DIR, "index.html")

    # Serve frontend pages, CSS and JS
    @app.get("/<path:filename>")
    def frontend_files(filename):
        return send_from_directory(FRONTEND_DIR, filename)

    return app
