from flask import Flask , jsonify
from flask_cors import CORS
from pos.central.models import db
from pos.central.routes import bp
from pos.config import Config
from pos.domain.exceptions import (
    PosError,
    TenderShortError,
    OfflineLimitError,
    ApprovalRequiredError,
    PciViolationError,
    ReturnRuleError,
    SyncError
)
from flask_migrate import Migrate



migrate=Migrate()


def create_app():
    app=Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"]=Config.DATABASE_URL
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"]=Config.SECRET_KEY


    db.init_app(app)
    migrate.init_app(app,db)
    app.register_blueprint(bp)

    @app.errorhandler(PosError)
    def handle_poserror(err):
        if isinstance(err,ApprovalRequiredError):
            code=403
        elif isinstance(err, (TenderShortError, ReturnRuleError, PciViolationError, OfflineLimitError)):
            code=422
        else:
            code=400

        return jsonify({"error": str(err)}), code

    @app.errorhandler(ValueError)
    def handleVAluerror(err):
        return jsonify({"error": str(err)}), 400


    return app