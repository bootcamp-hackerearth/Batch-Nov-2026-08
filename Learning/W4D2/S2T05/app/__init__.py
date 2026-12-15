import os
from flask import Flask
from app.config import config_by_name
from app.routes.students import students_bp


def create_app():
    app = Flask(__name__)

    config_name = os.getenv("APP_ENV", "development")
    app.config.from_object(config_by_name[config_name])

    app.register_blueprint(
        students_bp,
        url_prefix="/api/students"
    )

    return app