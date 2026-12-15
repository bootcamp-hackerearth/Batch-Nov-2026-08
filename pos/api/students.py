from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)

# Allow requests from the frontend running on port 5001
CORS(app, origins=["http://localhost:5001"])

# In-memory student data
students = [
    {"id": 1, "name": "Arun", "age": 22, "course": "Python"},
    {"id": 2, "name": "Kumar", "age": 23, "course": "Flask"}
]

# Validate student details
def validate_student(data):
    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    if not isinstance(data.get("name"), str) or not data["name"].strip():
        return "Name is required"

    if not isinstance(data.get("age"), int) or isinstance(data.get("age"), bool) or data["age"] <= 0:
        return "Age must be a positive integer"

    if not isinstance(data.get("course"), str) or not data["course"].strip():
        return "Course is required"

    return None

# GET - View all students
@app.route("/students", methods=["GET"])
def get_students():
    return jsonify(students), 200

# POST - Add a new student
@app.route("/students", methods=["POST"])
def add_student():
    data = request.get_json(silent=True)

    error = validate_student(data)
    if error:
        return jsonify({"error": error}), 400

    new_student = {
        "id": max([student["id"] for student in students], default=0) + 1,
        "name": data["name"].strip(),
        "age": data["age"],
        "course": data["course"].strip()
    }

    students.append(new_student)

    return jsonify(new_student), 201

# GET - View a student by ID
@app.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    for student in students:
        if student["id"] == student_id:
            return jsonify(student), 200

    return jsonify({"error": "Student not found"}), 404

# PUT - Update student details
@app.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    data = request.get_json(silent=True)

    error = validate_student(data)
    if error:
        return jsonify({"error": error}), 400

    for student in students:
        if student["id"] == student_id:
            student["name"] = data["name"].strip()
            student["age"] = data["age"]
            student["course"] = data["course"].strip()

            return jsonify(student), 200

    return jsonify({"error": "Student not found"}), 404

# DELETE - Remove a student
@app.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    for student in students:
        if student["id"] == student_id:
            students.remove(student)
            return jsonify({"message": "Student deleted successfully"}), 200

    return jsonify({"error": "Student not found"}), 404

# JSON error handler for 404
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Resource not found"}), 404


# JSON error handler for 500
@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({"error": "Internal server error"}), 500