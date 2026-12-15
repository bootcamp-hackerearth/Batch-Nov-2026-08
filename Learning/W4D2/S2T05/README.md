# W4D2 – S2-T05: Flask Blueprints & Application Factory

## 1. Objective

To understand and implement Flask Application Factory, Blueprints, and configuration classes by building a simple Students API.

## 2. Project Structure

```text
S2T05/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   └── routes/
│       ├── __init__.py
│       └── students.py
│
├── run.py
└── README.md
```

## 3. Concepts Implemented

### Application Factory
- Created a `create_app()` function.
- Used the Flask application factory pattern.
- Registered the Students Blueprint inside the application factory.

### Blueprints
- Created a Blueprint named `students`.
- Organized student-related API routes in `students.py`.
- Registered the Blueprint with the URL prefix `/api/students`.

### Configuration Classes
Created separate configuration classes:
- `Config` – Common configuration.
- `DevelopmentConfig` – Development environment.
- `TestingConfig` – Testing environment.
- `ProductionConfig` – Production environment.

Used environment variables to select the application configuration.

## 4. API Endpoints

Base URL: `http://127.0.0.1:5000`

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/students/` | Retrieve all students |
| POST | `/api/students/` | Create a student |

### GET – Retrieve Students

Response: `200 OK`

Returns the existing student records.

### POST – Create Student

Request body:

```json
{
    "name": "Kumar",
    "course": "Python"
}
```

Response: `201 Created`

Returns the newly created student.

### POST – Validation

An empty student name returns:

`400 Bad Request`

Message: `Name is required`

## 5. How to Run

Open the terminal in the S2T05 directory.

Run:

```bash
python run.py
```

Application URL:

`http://127.0.0.1:5000`

Students API URL:

`http://127.0.0.1:5000/api/students/`

## 6. Verification Results

| Test | Expected Status | Result |
|---|---:|---|
| GET all students | 200 | Passed |
| POST new student | 201 | Passed |
| POST with empty name | 400 | Passed |

## 7. Learning Outcomes

1. Understood the Flask Application Factory pattern.
2. Learned how to create and register Blueprints.
3. Understood URL prefixes.
4. Learned how to organize application configuration using classes.
5. Implemented GET and POST API endpoints.
6. Tested API responses and validation using Postman.

## 8. Tools Used

- Python 3.10
- Flask
- Visual Studio Code
- Postman
- Git and GitHub