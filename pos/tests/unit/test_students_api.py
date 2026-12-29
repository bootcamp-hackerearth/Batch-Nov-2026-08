import pytest
from pos.api.students import app, students


@pytest.fixture
def client():
    students[:] = [
        {"id": 1, "name": "Arun", "age": 22, "course": "Python"},
        {"id": 2, "name": "Kumar", "age": 23, "course": "Flask"}
    ]

    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


# Test GET all students
def test_get_students(client):
    response = client.get("/students")
    assert response.status_code == 200
    assert len(response.json) == 2


# Test GET student by ID
def test_get_student(client):
    response = client.get("/students/1")
    assert response.status_code == 200
    assert response.json["name"] == "Arun"


# Test POST student
def test_add_student(client):
    response = client.post("/students", json={
        "name": "Ravi",
        "age": 24,
        "course": "Python"
    })

    assert response.status_code == 201
    assert response.json["name"] == "Ravi"


# Test invalid student data
def test_invalid_student(client):
    response = client.post("/students", json={
        "name": "",
        "age": 24,
        "course": "Python"
    })

    assert response.status_code == 400


# Test PUT student
def test_update_student(client):
    response = client.put("/students/1", json={
        "name": "Arun Kumar",
        "age": 25,
        "course": "Flask"
    })

    assert response.status_code == 200
    assert response.json["name"] == "Arun Kumar"


# Test DELETE student
def test_delete_student(client):
    response = client.delete("/students/1")

    assert response.status_code == 200
    assert response.json["message"] == "Student deleted successfully"


# Test student not found
def test_student_not_found(client):
    response = client.get("/students/99")
    assert response.status_code == 404


# Test CORS
def test_cors(client):
    response = client.options(
        "/students",
        headers={
            "Origin": "http://localhost:5001",
            "Access-Control-Request-Method": "POST"
        }
    )

    assert response.status_code == 200
    assert response.headers["Access-Control-Allow-Origin"] == "http://localhost:5001"