
from flask import Flask
from api.extension import db


def create_app():
    app = Flask(__name__)

    app.config.from_object("config.Config")

    db.init_app(app)

    # Register API routes
    from api.routes import books_bp
    app.register_blueprint(books_bp)

    return app


# from flask import Flask
# from flask_migrate import Migrate
# from api.extension import db

# migrate = Migrate()


# def create_app():
#     app = Flask(__name__)

#     app.config.from_object("config.Config")

#     db.init_app(app)
#     migrate.init_app(app, db)

#     from api.routes import books_bp
#     app.register_blueprint(books_bp)

#     return app
