
from flask import Blueprint, jsonify, request

students_bp = Blueprint("students", __name__)

students = [
    {"id": 1, "name": "Arun", "course": "Python"},
    {"id": 2, "name": "Priya", "course": "Flask"}
]


@students_bp.route("/", methods=["GET"])
def get_students():
    return jsonify({
        "message": "Students retrieved successfully",
        "data": students
    }), 200


@students_bp.route("/", methods=["POST"])
def add_student():
    data = request.get_json()

    if not data or not data.get("name"):
        return jsonify({"message": "Name is required"}), 400

    student = {
        "id": len(students) + 1,
        "name": data["name"],
        "course": data.get("course", "")
    }

    students.append(student)

    return jsonify({
        "message": "Student created successfully",
        "data": student
    }), 201
