from flask import Flask , jsonify

from pos.central.models import db

from pos.config import Config

app=Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"]=Config.DATABASE_URL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

@app.route("/health")
def health():return jsonify({"status": "OK"}),200 