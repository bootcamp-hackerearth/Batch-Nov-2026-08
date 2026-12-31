
# from flask import Flask


# def create_app():
#     app = Flask(__name__)

#     from pos.api.routes import transactions_bp
#     from pos.api.returns import returns_bp
#     from pos.api.no_receipt_returns import no_receipt_returns_bp
#     from pos.api.sync import sync_bp
#     from pos.api.reconciliation import reconciliation_bp

#     app.register_blueprint(transactions_bp)
#     app.register_blueprint(returns_bp)
#     app.register_blueprint(no_receipt_returns_bp)
#     app.register_blueprint(sync_bp)
#     app.register_blueprint(reconciliation_bp)

#     return app



# import os

# from flask import Flask
# from flask_migrate import Migrate
# from flask_sqlalchemy import SQLAlchemy

# from pos.config import DATABASE_URL
# from pos.central.models.base import Base

# db = SQLAlchemy(model_class=Base)
# migrate = Migrate()


# def create_app():
#     app = Flask(__name__)

#     app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
#     app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
#     app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

#     if not app.config["SECRET_KEY"]:
#         raise RuntimeError("SECRET_KEY is missing from .env")

#     # Import all models so Alembic can discover their tables.
#     from pos.central.models import (
#         Base,
#         Txn,
#         TxnLine,
#         Tender,
#         ApprovalLog,
#         ReturnLine,
#         NoReceiptReturn,
#     )

#     # Use the existing SQLAlchemy model metadata.
#     # db.Model = Base

#     db.init_app(app)
#     migrate.init_app(app, db)

#     from pos.api.routes import transactions_bp
#     from pos.api.returns import returns_bp
#     from pos.api.no_receipt_returns import no_receipt_returns_bp
#     from pos.api.sync import sync_bp
#     from pos.api.reconciliation import reconciliation_bp

#     app.register_blueprint(transactions_bp)
#     app.register_blueprint(returns_bp)
#     app.register_blueprint(no_receipt_returns_bp)
#     app.register_blueprint(sync_bp)
#     app.register_blueprint(reconciliation_bp)

#     return app




import os

from flask import Flask
from flask_cors import CORS
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

from pos.config import DATABASE_URL
from pos.central.models.base import Base

db = SQLAlchemy(model_class=Base)
migrate = Migrate()


def create_app():
    app = Flask(__name__)

    # Allow requests from the local frontend.
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": [
                    "http://127.0.0.1:5501",
                    "http://localhost:5501"
                ]
            }
        }
    )

    app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

    if not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY is missing from .env")

    # Import all models so Alembic can discover their tables.
    from pos.central.models import (
        Base,
        Txn,
        TxnLine,
        Tender,
        ApprovalLog,
        ReturnLine,
        NoReceiptReturn,
    )

    db.init_app(app)
    migrate.init_app(app, db)

    from pos.api.routes import transactions_bp
    from pos.api.returns import returns_bp
    from pos.api.no_receipt_returns import no_receipt_returns_bp
    from pos.api.sync import sync_bp
    from pos.api.reconciliation import reconciliation_bp

    app.register_blueprint(transactions_bp)
    app.register_blueprint(returns_bp)
    app.register_blueprint(no_receipt_returns_bp)
    app.register_blueprint(sync_bp)
    app.register_blueprint(reconciliation_bp)

    @app.get("/api/v1/health")
    def health_check():
        return {
            "status": "success",
            "message": "POS API is running"
        }, 200

    return app
