"""The Flask API. create_app() builds the app (the app factory pattern)."""
from flask import Flask, Response, jsonify
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

from pos.database import db, migrate
from pos.exceptions import PosError


def create_app(config_object: str = "pos.api.settings.DevelopmentConfig") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_object)
    for name in ("SECRET_KEY", "SQLALCHEMY_DATABASE_URI"):
        if not app.config.get(name):
            raise RuntimeError(f"{name} is not set: copy .env.example to .env and fill it in")
    db.init_app(app)
    CORS(app, origins=app.config["CORS_ORIGINS"])
    from pos.database import models   # noqa: F401  (so Flask-Migrate sees every table)
    migrate.init_app(app, db)

    from pos.api.reconciliation import bp as reconciliation_bp   # imported here: they need db ready
    from pos.api.returns import bp as returns_bp
    from pos.api.sync import bp as sync_bp
    from pos.api.transactions import bp as transactions_bp
    app.register_blueprint(transactions_bp)
    app.register_blueprint(returns_bp)
    app.register_blueprint(sync_bp)
    app.register_blueprint(reconciliation_bp)

    # every error answers with JSON: {"error": "..."}
    @app.errorhandler(PosError)
    def handle_pos_error(error: PosError) -> tuple[Response, int]:
        return jsonify(error=str(error)), error.status_code

    @app.errorhandler(HTTPException)
    def handle_http_error(error: HTTPException) -> tuple[Response, int]:
        return jsonify(error=error.description), error.code or 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(error: Exception) -> tuple[Response, int]:
        app.logger.exception("unexpected error")
        return jsonify(error="internal server error"), 500

    return app