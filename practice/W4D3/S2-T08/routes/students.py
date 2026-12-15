
from flask import Blueprint, request, jsonify

students_bp = Blueprint("students", __name__)

students = []

# GET students
@students_bp.route("", methods=["GET"])
def get_students():
    return jsonify(students), 200

# POST student
@students_bp.route("", methods=["POST"])
def create_student():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    if not data.get("name") or not data.get("email"):
        return jsonify({"error": "Name and email are required"}), 400

    student = {
        "id": len(students) + 1,
        "name": data["name"],
        "email": data["email"]
    }

    students.append(student)

    return jsonify(student), 201
