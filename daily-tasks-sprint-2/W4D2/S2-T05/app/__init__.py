
from flask import Flask
from app.config import DevelopmentConfig
from app.routes.students import students_bp


def create_app(config_class=DevelopmentConfig):
    app = Flask(__name__)

    # Load application configuration
    app.config.from_object(config_class)

    # Register students blueprint
    app.register_blueprint(
        students_bp,
        url_prefix="/api/students"
    )
    @app.route("/")
    def home():
        return {
            "message": "Welcome to Students API",
            "status": "Running"
        }, 200

    return app
