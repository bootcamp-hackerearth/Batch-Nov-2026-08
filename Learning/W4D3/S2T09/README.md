# W4D3 – CRUD APIs, Validation & CORS

## Objective
Implemented a Students REST API using Flask to understand CRUD operations, input validation, JSON error handling, and CORS.

## Implementation

Created the API inside the existing POS project:

`pos/api/students.py`

### CRUD Operations

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/students` | View all students |
| GET | `/students/<id>` | View a student by ID |
| POST | `/students` | Add a student |
| PUT | `/students/<id>` | Update student details |
| DELETE | `/students/<id>` | Delete a student |

### Validation
- Name must be a non-empty string.
- Age must be a positive integer.
- Course must be a non-empty string.
- Invalid input returns HTTP 400.

### Error Handling
- Missing student returns HTTP 404.
- Unknown routes return a JSON 404 response.
- Internal server errors have a JSON 500 handler.

### CORS
Configured Flask-CORS to allow requests from:

`http://localhost:5001`

## Run the API

```bash
python -m flask --app pos.api.students run --port 5000
```

## Testing

Tested the API using Postman:
- GET, POST, PUT and DELETE operations.
- Valid and invalid student data.
- Student not found response.
- CORS preflight request.

## Automated Tests

Test file:

`pos/tests/unit/test_students_api.py`

Run API tests:

```bash
python -m pytest pos/tests/unit/test_students_api.py -v
```

Result: 8 passed.

Run complete POS unit tests:

```bash
python -m pytest pos/tests/unit -v
```

Result: 73 passed.

## Learning Outcome

Learned how to build REST APIs using Flask, implement CRUD operations, validate JSON input, handle errors, configure CORS, and test API endpoints using Postman and pytest.

**Note:** Student data is stored in an in-memory list and resets when the server restarts.