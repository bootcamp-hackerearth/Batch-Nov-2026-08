from flask import Flask

from pos.api.transactions import transactions_bp

app = Flask(__name__)

app.register_blueprint(transactions_bp)


if __name__ == "__main__":
    app.run(debug=True)