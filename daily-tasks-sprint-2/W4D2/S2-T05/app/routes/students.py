
from flask import Blueprint, jsonify

students_bp = Blueprint(
    "students",
    __name__
)

# Temporary student data
students = [
    {
        "id": 1,
        "name": "Arun",
        "course": "Python"
    },
    {
        "id": 2,
        "name": "Priya",
        "course": "Flask"
    },
    {
        "id": 3,
        "name": "Kumar",
        "course": "Django"
    }
]


# GET - Retrieve all students
@students_bp.route("/", methods=["GET"])
def get_students():

    return jsonify({
        "message": "Students retrieved successfully",
        "data": students
    }), 200


# GET - Retrieve student by ID
@students_bp.route("/<int:student_id>", methods=["GET"])
def get_student(student_id):

    student = next(
        (
            s for s in students
            if s["id"] == student_id
        ),
        None
    )

    if student is None:
        return jsonify({
            "error": "Student not found"
        }), 404

    return jsonify({
        "message": "Student retrieved successfully",
        "data": student
    }), 200
