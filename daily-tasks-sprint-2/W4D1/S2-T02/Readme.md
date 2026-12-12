# S2-T02 – Flask Basics & HTTP Essentials
**Sprint:** 2  
**Week:** 4  
**Day:** 1  
**Task Type:** Guided Hands-on Task

## 1. Objective

To understand Flask basics and HTTP essentials by creating a simple Flask application, implementing GET and POST endpoints, handling JSON data, and returning appropriate HTTP status codes.

## 2. Tools and Technologies

- Python
- Flask
- HTTP
- JSON
- Postman
- PowerShell
- VS Code

## 3. Project Structure

```text
assignment-4/
│
├── app.py
└── requirements.txt
```

## 4. Flask Installation

Created a virtual environment and installed Flask.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install Flask
pip freeze > requirements.txt
```

## 5. Implementation

Created a Flask application in `app.py`.

Implemented the following endpoints:

| HTTP Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Displays welcome message |
| GET | `/trainees` | Retrieves all trainees |
| POST | `/trainees` | Adds a new trainee |

### GET Request

Retrieves trainee information in JSON format.

### POST Request

Accepts trainee details through a JSON request body and adds a new trainee.

### Input Validation

- Checks whether the JSON body is provided.
- Checks whether name and course fields are available.
- Returns an error response for invalid input.

## 6. HTTP Status Codes Implemented

| Status Code | Description |
|---|---|
| 200 | Successful GET request |
| 201 | Trainee successfully created |
| 400 | Invalid or missing input |

## 7. Running the Application

Command used:

```powershell
flask --app app run --debug
```

Application URL:

`http://127.0.0.1:5000`

## 8. Postman Testing

Tested the following scenarios:

1. Hello Flask – GET request.
2. Get all trainees – GET request.
3. Add a trainee – POST request.
4. Add trainee with missing fields – Invalid POST request.
5. Submit an empty JSON body – Invalid POST request.

All endpoints were tested using Postman, and the requests were saved in a Postman collection.

## 9. Learning Outcomes

- Understood Flask application structure.
- Learned HTTP methods such as GET and POST.
- Understood how to receive JSON data using Flask.
- Learned to return JSON responses using `jsonify()`.
- Understood HTTP status codes.
- Practiced API testing using Postman.

## 10. Conclusion

Successfully created a basic Flask application with GET and POST endpoints, JSON handling, and input validation. Tested the endpoints using Postman and understood the fundamentals required for Sprint 2 implementation.

**Task:** S2-T02 – Completed