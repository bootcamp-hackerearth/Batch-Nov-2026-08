# S2-T08 – CRUD APIs, Validation & CORS

**Sprint:** 2  
**Week / Day:** W4D3  
**Task:** Guided Hands-on Task  
**Technology:** Python, Flask, Flask-CORS, HTML, JavaScript

---

## 1. Objective

The objective of this task is to implement Student CRUD APIs using Flask, perform input validation, handle errors with JSON responses, enable CORS, and test API functionality.

## 2. Technologies Used

- Python
- Flask
- Flask-CORS
- HTML
- JavaScript
- Postman
- VS Code

## 3. Project Structure

```text
S2-T08/
│
├── app.py
├── index.html
├── requirements.txt
└── .venv/
```

## 4. Environment Setup

Created a Python virtual environment and installed the required packages.

```bash
python -m venv .venv
```

Activate the virtual environment:

```powershell
.venv\Scripts\Activate
```

Install dependencies:

```bash
pip install flask flask-cors
```

Generate the requirements file:

```bash
pip freeze > requirements.txt
```

## 5. CRUD API Implementation

Implemented Student CRUD operations using an in-memory Python list.

| Operation | HTTP Method | Endpoint | Description |
|---|---|---|---|
| Create | POST | `/students` | Add a new student |
| Read All | GET | `/students` | Retrieve all students |
| Read by ID | GET | `/students/<id>` | Retrieve a student by ID |
| Update | PUT | `/students/<id>` | Update student details |
| Delete | DELETE | `/students/<id>` | Delete a student |

Student details include:
- Student ID
- Name
- Age
- Email

## 6. Input Validation

Implemented validation to ensure that student details are correct before processing requests.

| Field | Validation |
|---|---|
| Name | Required and cannot be empty |
| Age | Must be a positive integer |
| Email | Must have a valid-looking email format |
| Request Body | Must contain valid JSON |

Invalid requests return appropriate error messages with HTTP 400 status codes.

## 7. JSON Error Handling

Implemented Flask error handlers to return consistent JSON responses.

| Status Code | Description |
|---|---|
| 400 | Bad Request |
| 404 | Resource Not Found |
| 405 | Method Not Allowed |
| 500 | Internal Server Error |

Example error response:

```json
{
    "success": false,
    "error": "Student not found"
}
```

## 8. CORS Configuration

Installed and configured Flask-CORS to allow communication between the frontend and backend.

```python
from flask_cors import CORS

CORS(app, origins=[
    "http://localhost:5001",
    "http://127.0.0.1:5001"
])
```

The frontend and backend run on different ports.

- Backend: `http://localhost:5000`
- Frontend: `http://localhost:5001`

Created an `index.html` page with a **Get Students** button to test browser-based communication with the Flask API.

### CORS Testing Result

Successfully opened the frontend at:

`http://localhost:5001/`

Clicked the Get Students button and received the following response from the backend:

```json
{
    "data": [],
    "success": true
}
```

This confirmed that browser-based communication between the frontend and backend was working successfully.

## 9. Running the Application

### Terminal 1 – Flask Backend

```bash
python app.py
```

Backend URL:

`http://localhost:5000`

### Terminal 2 – Frontend Server

```bash
python -m http.server 5001 --bind 127.0.0.1
```

Frontend URL:

`http://localhost:5001/`

Both servers were started separately to test frontend and backend communication.

## 10. Testing Performed

| Test Case | Expected Result | Status |
|---|---|---|
| Flask backend startup | API running message | Completed |
| Frontend startup | HTML page loads | Completed |
| GET all students through browser | JSON response received | Passed |
| CORS communication | Frontend accesses backend | Passed |

## 11. Key Learnings

- Understood and implemented Create, Read, Update, and Delete operations using Flask.
- Learned how to validate incoming JSON request data.
- Implemented JSON error handlers with appropriate HTTP status codes.
- Configured CORS using Flask-CORS.
- Understood communication between frontend and backend running on different ports.
- Tested browser-based API communication using HTML and JavaScript.

## 12. Conclusion

Successfully set up a Flask-based Student CRUD API with an in-memory list, input validation, JSON error handling, and CORS configuration.

The frontend was successfully connected to the backend running on different ports, and the GET Students API returned the expected JSON response.

**Task:** S2-T08 – Guided Hands-on Task  
**Progress:** CRUD implementation, validation, and CORS setup completed; browser-based CORS testing passed. Complete the remaining CRUD and validation test cases in Postman for final verification.
