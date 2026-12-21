"""Database setup: one shared SQLAlchemy object that the models and the app use."""
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()
migrate = Migrate()