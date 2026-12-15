
# from flask import Blueprint, request, jsonify

# students_bp = Blueprint("students", __name__)

# students = []

# # GET students
# @students_bp.route("", methods=["GET"])
# def get_students():
#     return jsonify(students), 200

# # POST student
# @students_bp.route("", methods=["POST"])
# def create_student():
#     data = request.get_json(silent=True)

#     if not isinstance(data, dict):
#         return jsonify({"error": "Invalid JSON"}), 400

#     if not data.get("name") or not data.get("email"):
#         return jsonify({"error": "Name and email are required"}), 400

#     student = {
#         "id": len(students) + 1,
#         "name": data["name"],
#         "email": data["email"]
#     }

#     students.append(student)

#     return jsonify(student), 201



from flask import Blueprint, request, jsonify


def validate_student(data):
    if not isinstance(data, dict):
        return "Invalid JSON"

    name = data.get("name")
    email = data.get("email")

    if not isinstance(name, str) or not name.strip():
        return "Name is required"

    if not isinstance(email, str) or not email.strip():
        return "Email is required"

    if "@" not in email or "." not in email.split("@")[-1]:
        return "Invalid email format"

    return None




students_bp = Blueprint("students", __name__)

students = []

# GET all students
@students_bp.route("", methods=["GET"])
def get_students():
    return jsonify(students), 200


# GET student by ID
@students_bp.route("/<int:student_id>", methods=["GET"])
def get_student(student_id):
    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    return jsonify(student), 200


# CREATE student
@students_bp.route("", methods=["POST"])
def create_student():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    error = validate_student(data)
    if error:
        return jsonify({"error": error}), 400

    student = {
        "id": max((s["id"] for s in students), default=0) + 1,
        "name": data["name"],
        "email": data["email"]
    }

    students.append(student)

    return jsonify(student), 201


# UPDATE student
@students_bp.route("/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON"}), 400

    error = validate_student(data)
    if error:
        return jsonify({"error": error}), 400

    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    student["name"] = data["name"]
    student["email"] = data["email"]

    return jsonify(student), 200


# DELETE student
@students_bp.route("/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    students.remove(student)

    return jsonify({"message": "Student deleted successfully"}), 200
