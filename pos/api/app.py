import os
from pathlib import Path
from sqlalchemy.engine import URL

from dotenv import load_dotenv
from flask import Flask, render_template
from flask_migrate import Migrate

from pos.api.transactions import transactions_bp
from pos.database.extensions import db

load_dotenv()

app = Flask(
    __name__,
    template_folder="../frontend/templates",
    static_folder="../frontend",
    static_url_path="/static"
)

database_url = os.getenv(
    "DATABASE_URL",
    "sqlite:///pos_transactions.db"
)

# Resolve relative SQLite paths from the project root
if database_url.startswith("sqlite:///"):
    sqlite_path = database_url[len("sqlite:///"):]

    if not Path(sqlite_path).is_absolute():
        project_root = Path(__file__).resolve().parents[2]

        database_url = URL.create(
            "sqlite",
            database=str((project_root / sqlite_path).resolve())
        ).render_as_string(hide_password=False)

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

migrate = Migrate(app, db)

app.register_blueprint(transactions_bp)


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)