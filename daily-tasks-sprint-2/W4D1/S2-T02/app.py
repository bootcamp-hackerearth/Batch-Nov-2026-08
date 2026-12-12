
from flask import Flask, request, jsonify

app = Flask(__name__)

# Temporary trainee data
trainees = [
    {
        "id": 1,
        "name": "Arun",
        "course": "Python"
    },
    {
        "id": 2,
        "name": "Priya",
        "course": "Flask"
    }
]


# 1. Hello route
@app.route("/")
def home():
    return "Welcome to Flask Application!"


# 2. GET - Retrieve all trainees
@app.route("/trainees", methods=["GET"])
def get_trainees():

    return jsonify({
        "message": "Trainees retrieved successfully",
        "data": trainees
    }), 200


# 3. POST - Add a new trainee
@app.route("/trainees", methods=["POST"])
def add_trainee():

    data = request.get_json(silent=True)

    # Validate JSON input
    if not data:
        return jsonify({
            "error": "JSON body is required"
        }), 400

    name = data.get("name")
    course = data.get("course")

    if not name or not course:
        return jsonify({
            "error": "Name and course are required"
        }), 400

    new_trainee = {
        "id": len(trainees) + 1,
        "name": name,
        "course": course
    }

    trainees.append(new_trainee)

    return jsonify({
        "message": "Trainee created successfully",
        "data": new_trainee
    }), 201


if __name__ == "__main__":
    app.run(debug=True)
