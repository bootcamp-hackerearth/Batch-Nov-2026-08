
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)

# Enable CORS for the specified frontend origin
CORS(app, origins=["http://localhost:5001","http://127.0.0.1:5001"])

# In-memory student storage
students = []
next_id = 1


# JSON error handler
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "success": False,
        "error": "Resource not found"
    }), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({
        "success": False,
        "error": "Method not allowed"
    }), 405


@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({
        "success": False,
        "error": "Internal server error"
    }), 500


# CREATE - Add a student
@app.route("/students", methods=["POST"])
def create_student():
    global next_id

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "Request body must be valid JSON"
        }), 400

    name = data.get("name")
    age = data.get("age")
    email = data.get("email")

    if not isinstance(name, str) or not name.strip():
        return jsonify({
            "success": False,
            "error": "Name is required"
        }), 400

    if type(age) is not int or age <= 0:
        return jsonify({
            "success": False,
            "error": "Age must be a positive integer"
        }), 400

    if not isinstance(email, str) or "@" not in email or "." not in email.split("@")[-1]:
        return jsonify({
            "success": False,
            "error": "Enter a valid email address"
        }), 400

    student = {
        "id": next_id,
        "name": name.strip(),
        "age": age,
        "email": email.strip()
    }

    students.append(student)
    next_id += 1

    return jsonify({
        "success": True,
        "message": "Student created successfully",
        "data": student
    }), 201


# READ - Get all students
@app.route("/students", methods=["GET"])
def get_students():
    return jsonify({
        "success": True,
        "data": students
    }), 200


# READ - Get student by ID
@app.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    for student in students:
        if student["id"] == student_id:
            return jsonify({
                "success": True,
                "data": student
            }), 200

    return jsonify({
        "success": False,
        "error": "Student not found"
    }), 404


# UPDATE - Update student
@app.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "Request body must be valid JSON"
        }), 400

    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        return jsonify({
            "success": False,
            "error": "Student not found"
        }), 404

    name = data.get("name")
    age = data.get("age")
    email = data.get("email")

    if not isinstance(name, str) or not name.strip():
        return jsonify({
            "success": False,
            "error": "Name is required"
        }), 400

    if type(age) is not int or age <= 0:
        return jsonify({
            "success": False,
            "error": "Age must be a positive integer"
        }), 400

    if not isinstance(email, str) or "@" not in email or "." not in email.split("@")[-1]:
        return jsonify({
            "success": False,
            "error": "Enter a valid email address"
        }), 400

    student["name"] = name.strip()
    student["age"] = age
    student["email"] = email.strip()

    return jsonify({
        "success": True,
        "message": "Student updated successfully",
        "data": student
    }), 200


# DELETE - Delete student
@app.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    for student in students:
        if student["id"] == student_id:
            students.remove(student)

            return jsonify({
                "success": True,
                "message": "Student deleted successfully"
            }), 200

    return jsonify({
        "success": False,
        "error": "Student not found"
    }), 404
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "success": True,
        "message": "Student CRUD API is running"
    }), 200

if __name__ == "__main__":
    app.run(debug=True, port=5000)
