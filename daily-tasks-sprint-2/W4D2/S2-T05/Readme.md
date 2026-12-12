# S2-T05 – Blueprints & the App Factory

**Sprint:** 2  
**Week:** 4  
**Day:** 2  
**Task Type:** Guided Hands-on Task

## 1. Objective

To implement Flask Blueprints and the Application Factory pattern by organizing the application into separate modules, creating a students blueprint, adding environment-based configuration classes, and testing API endpoints using Postman.

## 2. Tools and Technologies

- Python
- Flask
- Flask Blueprints
- Application Factory Pattern
- Python-dotenv
- Environment Variables
- Postman
- VS Code

## 3. Project Structure

```text
s2-t05/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   │
│   └── routes/
│       ├── __init__.py
│       └── students.py
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── run.py
```

## 4. Install Dependencies

Created a virtual environment and installed the required packages.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install Flask python-dotenv

pip freeze > requirements.txt
```

## 5. Application Factory

Created the Flask application inside the `create_app()` function.

**File:** `app/__init__.py`

```python
from flask import Flask
from app.config import DevelopmentConfig
from app.routes.students import students_bp

def create_app():
    app = Flask(__name__)

    app.config.from_object(DevelopmentConfig)

    app.register_blueprint(
        students_bp,
        url_prefix="/api/students"
    )

    return app
```

**Explanation:**

- `create_app()` creates the Flask application.
- Configuration is loaded using `from_object()`.
- The students blueprint is registered.
- The configured application is returned.

## 6. Students Blueprint

Created a separate blueprint to manage student-related API endpoints.

**File:** `app/routes/students.py`

```python
from flask import Blueprint, jsonify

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

@students_bp.route("/<int:student_id>", methods=["GET"])
def get_student(student_id):
    student = next(
        (s for s in students if s["id"] == student_id),
        None
    )

    if student is None:
        return jsonify({"error": "Student not found"}), 404

    return jsonify({"data": student}), 200
```

**Explanation:**

- `Blueprint()` creates the students blueprint.
- `GET /` retrieves all students.
- `GET /<int:student_id>` retrieves a specific student.
- A 404 response is returned when the student does not exist.

## 7. Configuration Classes

Created configuration classes to manage application settings.

**File:** `app/config.py`

```python
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "development-secret")

class DevelopmentConfig(Config):
    DEBUG = True

class ProductionConfig(Config):
    DEBUG = False
```

**Explanation:**

- `Config` contains common configuration settings.
- `os.getenv()` reads values from environment variables.
- `DevelopmentConfig` enables debug mode.
- `ProductionConfig` disables debug mode.
- `load_dotenv()` loads variables from the `.env` file.

## 8. Environment Variables

**File:** `.env`

```env
SECRET_KEY=my-local-development-key
```

**File:** `.env.example`

```env
SECRET_KEY=replace-with-your-secret-key
```

The `.env` file contains local environment-specific values and should not be committed to GitHub.

## 9. Run the Application

**File:** `run.py`

```python
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run()
```

Run the application using:

```powershell
python run.py
```

Base URL:

`http://127.0.0.1:5000`

## 10. API Endpoints

| HTTP Method | Endpoint | Description | Status |
|---|---|---|---|
| GET | `/api/students/` | Retrieve all students | 200 |
| GET | `/api/students/1` | Retrieve student with ID 1 | 200 |
| GET | `/api/students/99` | Student not found | 404 |

## 11. Postman Testing

Tested the following URLs using Postman:

**Test 1: Get all students**

`GET http://127.0.0.1:5000/api/students/`

Expected status: `200 OK`

**Test 2: Get student by ID**

`GET http://127.0.0.1:5000/api/students/1`

Expected status: `200 OK`

**Test 3: Student not found**

`GET http://127.0.0.1:5000/api/students/99`

Expected status: `404 Not Found`

Saved the API requests in a Postman collection.

## 12. Key Learning Outcomes

- Learned how to organize a Flask project using packages.
- Implemented the Application Factory pattern.
- Created and registered a students blueprint.
- Used URL prefixes to organize API endpoints.
- Learned configuration classes and inheritance.
- Read environment variables using `os.getenv()`.
- Used `python-dotenv` to load `.env` values.
- Tested blueprint endpoints using Postman.

## 13. Conclusion

Successfully implemented a modular Flask application using Blueprints and the Application Factory pattern. Created student-related API endpoints, configured environment variables using configuration classes, and verified the API URLs using Postman.

**Task:** S2-T05 – Completed