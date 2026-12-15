
from flask import Flask, request, jsonify

app = Flask(__name__)

users = []

@app.route('/')
def hello():
    return 'Hello, World!'

# GET endpoint
@app.route("/users", methods=["GET"])
def get_users():
    return jsonify(users), 200

# POST endpoint
@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    if not data.get("name") or not data.get("email"):
        return jsonify({"error": "Name and email are required"}), 400

    new_user = {
        "id": len(users) + 1,
        "name": data["name"],
        "email": data["email"]
    }

    users.append(new_user)

    return jsonify(new_user), 201


if __name__ == '__main__':
    app.run(debug=True)
