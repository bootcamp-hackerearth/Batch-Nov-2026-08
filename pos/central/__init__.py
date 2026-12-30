from flask import Flask, jsonify
from flask_cors import CORS
from flask_migrate import Migrate
from pos.central.models import db
from pos.central.routes_transactions import transactions_bp
from pos.central.routes_returns import returns_bp
from pos.central.routes_sync import sync_bp
from pos.central.routes_reconciliation import reconciliation_bp
from pos.config import Config
from pos.domain.exceptions import (
    PosError,
    TenderShortError,
    OfflineLimitError,
    ApprovalRequiredError,
    PciViolationError,
    ReturnRuleError,
)

migrate=Migrate()


def create_app():
    app=Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"]=Config.DATABASE_URL
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"]=False
    app.config["SECRET_KEY"]=Config.SECRET_KEY

    CORS(app)
    db.init_app(app)
    migrate.init_app(app,db)
    app.register_blueprint(transactions_bp)
    app.register_blueprint(returns_bp)
    app.register_blueprint(sync_bp)
    app.register_blueprint(reconciliation_bp)

    @app.errorhandler(PosError)
    def handle_pos_error(err):
        if isinstance(err, ApprovalRequiredError):
            code=403
        elif isinstance(err, (TenderShortError, ReturnRuleError, PciViolationError, OfflineLimitError)):
            code=422
        else:
            code=400

        return jsonify({"error": str(err)}), code

    @app.errorhandler(ValueError)
    def handle_value_error(err):
        return jsonify({"error": str(err)}), 400

    return app
