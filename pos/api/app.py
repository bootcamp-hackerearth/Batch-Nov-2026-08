import os
from pathlib import Path
from sqlalchemy.engine import URL

from dotenv import load_dotenv
from flask import Flask, render_template
from flask_migrate import Migrate

from pos.api.transactions import transactions_bp
from pos.database.extensions import db


# ==========================================
# LOAD ENVIRONMENT VARIABLES
# ==========================================

load_dotenv()


# ==========================================
# INITIALIZE FLASK APPLICATION
# ==========================================

app = Flask(
    __name__,
    template_folder="../frontend/templates",
    static_folder="../frontend",
    static_url_path="/static"
)


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

database_url = os.getenv(
    "DATABASE_URL",
    "sqlite:///pos_transactions.db"
)

# Resolve relative SQLite paths from project root
if database_url.startswith("sqlite:///"):

    sqlite_path = database_url[len("sqlite:///"):]

    if not Path(sqlite_path).is_absolute():

        project_root = Path(__file__).resolve().parents[2]

        database_url = URL.create(
            "sqlite",
            database=str((project_root / sqlite_path).resolve())
        ).render_as_string(hide_password=False)


# ==========================================
# FLASK CONFIGURATION
# ==========================================

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = database_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False


# ==========================================
# INITIALIZE DATABASE AND MIGRATIONS
# ==========================================

db.init_app(app)
migrate = Migrate(app, db)


# ==========================================
# REGISTER API BLUEPRINT
# ==========================================

app.register_blueprint(transactions_bp)


# ==========================================
# FRONTEND PAGE ROUTES
# ==========================================

# Login page
@app.route("/", methods=["GET"])
@app.route("/login", methods=["GET"])
def login_page():
    return render_template("login.html")


# Dashboard page
@app.route("/dashboard", methods=["GET"])
def home():
    return render_template("index.html")


# New Sale / Transaction page
@app.route("/transactions", methods=["GET"])
def transaction_page():
    return render_template("transaction.html")


# Receipt-based Return page
@app.route("/returns", methods=["GET"])
def returns_page():
    return render_template("return.html")


# No-Receipt Return page
@app.route("/returns/no-receipt", methods=["GET"])
def no_receipt_returns_page():
    return render_template("no_receipt_return.html")


# Void Transaction page
@app.route("/void", methods=["GET"])
def void_page():
    return render_template("void.html")


# Offline Sync page
@app.route("/sync", methods=["GET"])
def sync_page():
    return render_template("sync.html")


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":
    app.run(debug=True)