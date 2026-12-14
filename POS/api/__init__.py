
from flask import Flask


def create_app():
    app = Flask(__name__)

    from pos.api.routes import transactions_bp

    app.register_blueprint(transactions_bp)

    return app
