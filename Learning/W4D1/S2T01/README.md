## Flask Basics & HTTP Essentials

## 1. Introduction
Today I learned the basics of Flask and HTTP. Flask is a Python framework used to create web applications and REST APIs.

## 2. What is Flask?
- Flask is a lightweight Python web framework.
- It is used to create APIs and web applications.
- It helps the client and server communicate.
- It handles requests and sends responses.

## 3. What is HTTP?
HTTP stands for HyperText Transfer Protocol.

It is used for communication between a client and a server.

Example:
1. Client sends a request.
2. Flask server receives the request.
3. Server processes the request.
4. Server sends a response to the client.

## 4. HTTP Methods

- GET - Used to get data.
- POST - Used to create new data.
- PUT - Used to update existing data.
- PATCH - Used to update part of the data.
- DELETE - Used to delete data.

## 5. HTTP Status Codes

- 200 - Request successful.
- 201 - New data created successfully.
- 400 - Bad request.
- 401 - Unauthorized.
- 403 - Access forbidden.
- 404 - Data not found.
- 405 - Method not allowed.
- 500 - Internal server error.

## 6. Important Flask Terms

- Flask - Python web framework.
- Route - Defines a URL for an API.
- View Function - Function that handles a request.
- request - Used to get incoming request data.
- jsonify() - Used to return data in JSON format.
- app.run() - Starts the Flask server.

## 7. Simple Flask Example

```python
from flask import Flask, jsonify

app = Flask(__name__)

products = [
    {"id": "P101", "name": "Rice", "price": 60},
    {"id": "P102", "name": "Sugar", "price": 45}
]

@app.route("/products", methods=["GET"])
def get_products():
    return jsonify(products), 200

if __name__ == "__main__":
    app.run(debug=True)
```

