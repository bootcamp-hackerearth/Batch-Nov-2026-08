# W4D3 – S2-T07: CRUD APIs, Validation & CORS
**Sprint:** 2  
**Week / Day:** W4D3  
**Task Type:** Foundation / Learning Task  
**Project:** RET-CP-02 (POS System)

---

## 1. Introduction

This assignment covers three important backend development concepts: CRUD APIs, API Validation, and CORS. These concepts help build reliable, secure, and maintainable REST APIs for the RET-CP-02 POS application.

## 2. CRUD APIs

CRUD stands for Create, Read, Update, and Delete. These are the four basic operations used to manage application data.

### CRUD Operations

| Operation | HTTP Method | Purpose | Example |
|---|---|---|---|
| Create | POST | Add new data | Create a new product |
| Read | GET | Retrieve existing data | View product details |
| Update | PUT/PATCH | Modify existing data | Update product price |
| Delete | DELETE | Remove existing data | Delete a product |

### Why CRUD APIs Are Used

- To perform basic database operations through HTTP requests.
- To manage application data efficiently.
- To allow frontend applications to communicate with backend services.
- To maintain a structured approach to data management.

### Application in RET-CP-02

CRUD APIs can be used to manage:
- Products and inventory.
- Customer information.
- Sales transactions.
- Discounts and product details.

### Example Flask CRUD Routes

```python
from flask import Blueprint, request, jsonify

product_bp = Blueprint("products", __name__)

products = []

# CREATE
@product_bp.route("/products", methods=["POST"])
def create_product():
    data = request.get_json()
    products.append(data)
    return jsonify({"message": "Product created"}), 201

# READ
@product_bp.route("/products", methods=["GET"])
def get_products():
    return jsonify(products), 200

# UPDATE
@product_bp.route("/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    if product_id >= len(products):
        return jsonify({"error": "Product not found"}), 404

    data = request.get_json()
    products[product_id] = data
    return jsonify({"message": "Product updated"}), 200

# DELETE
@product_bp.route("/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    if product_id >= len(products):
        return jsonify({"error": "Product not found"}), 404

    products.pop(product_id)
    return jsonify({"message": "Product deleted"}), 200
```

*Note: This is a basic learning example using an in-memory list. Actual RET-CP-02 implementation should use database models and persistent storage.*

---

## 3. API Validation

API validation is the process of checking incoming request data before processing or storing it in the database.

### Why Validation Is Important

- Prevents invalid or incomplete data from entering the database.
- Ensures data consistency and accuracy.
- Prevents unexpected application errors.
- Improves API reliability.
- Helps protect against invalid user inputs.

### Common Types of Validation

| Validation | Description | Example |
|---|---|---|
| Required Field | Checks whether a field is provided | Product name must not be empty |
| Data Type | Checks the expected data type | Price must be numeric |
| Length | Checks minimum or maximum length | Product name length |
| Range | Checks permitted values | Quantity must be non-negative |
| Format | Checks the correct input format | Valid email address |
| Uniqueness | Prevents duplicate values | Unique product ID or SKU |

### Example Flask Validation

```python
from flask import request, jsonify

@product_bp.route("/validate-product", methods=["POST"])
def validate_product():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data"}), 400

    name = data.get("name")
    price = data.get("price")
    quantity = data.get("quantity")

    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Product name is required"}), 400

    if isinstance(price, bool) or not isinstance(price, (int, float)) or price < 0:
        return jsonify({"error": "Price must be a non-negative number"}), 400

    if type(quantity) is not int or quantity < 0:
        return jsonify({"error": "Quantity must be a non-negative integer"}), 400

    return jsonify({"message": "Product data is valid"}), 200
```

### Application in RET-CP-02

Validation is important in the POS application for:

- Checking product names and prices before adding products.
- Ensuring transaction amounts are valid.
- Checking discount percentages against permitted limits.
- Validating mobile numbers and customer details.
- Preventing negative quantities and invalid payment values.

For example, the POS system must validate that a transaction amount does not exceed the permitted daily transaction limit.

---

## 4. CORS (Cross-Origin Resource Sharing)

CORS stands for Cross-Origin Resource Sharing. It is a browser security mechanism that controls whether a frontend application can access resources from a different origin.

An origin consists of:
- Protocol (HTTP or HTTPS).
- Domain name.
- Port number.

For example:

- Frontend: `http://localhost:3000`
- Backend: `http://localhost:5000`

Since the ports are different, these are considered different origins.

### Why CORS Is Used

- Allows authorized frontend applications to communicate with backend APIs.
- Controls cross-origin requests.
- Helps prevent unauthorized browser-based access.
- Supports communication between separately hosted frontend and backend applications.

### How CORS Works

1. The frontend sends a request to the backend API.
2. The browser checks the CORS policy.
3. The backend returns appropriate CORS response headers.
4. The browser allows or blocks frontend access based on those headers.

For certain requests, the browser first sends a preflight OPTIONS request to check whether the actual request is permitted.

### Configuring CORS in Flask

Install Flask-CORS:

```bash
pip install flask-cors
```

Configure it in the Flask application:

```python
from flask import Flask
from flask_cors import CORS

app = Flask(__name__)

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": ["http://localhost:3000"]
        }
    },
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
)
```

This configuration allows the specified frontend origin to access API endpoints under `/api/`.

**Important:** In production, configure only trusted frontend origins instead of allowing every origin.

### Application in RET-CP-02

- Allows the POS frontend to communicate with the Flask backend.
- Supports API requests for products, inventory, and transactions.
- Helps integrate frontend and backend applications running on different ports or domains.

---

## 5. Important Files and Framework Features

| File / Feature | Purpose |
|---|---|
| `app.py` / `__init__.py` | Initializes the Flask application |
| `routes.py` | Defines API endpoints and HTTP methods |
| `models.py` | Defines database models |
| `schemas.py` | Defines request validation schemas, if used |
| `services.py` | Contains application business logic |
| `extensions.py` | Initializes shared extensions |
| Flask Blueprint | Organizes API routes into modules |
| Flask-CORS | Handles cross-origin resource sharing |
| `request.get_json()` | Reads JSON request data |
| `jsonify()` | Returns JSON responses |
| HTTP Status Codes | Communicate request success or failure |

---

## 6. HTTP Status Codes

| Status Code | Meaning | Usage |
|---|---|---|
| 200 | OK | Successful GET or UPDATE |
| 201 | Created | Resource successfully created |
| 204 | No Content | Successful deletion without a response body |
| 400 | Bad Request | Invalid request data |
| 401 | Unauthorized | Authentication required or failed |
| 403 | Forbidden | Access is not permitted |
| 404 | Not Found | Requested resource does not exist |
| 409 | Conflict | Duplicate or conflicting data |
| 500 | Internal Server Error | Unexpected server-side error |

---

## 7. Implementation Flow in RET-CP-02

The general flow of a CRUD API with validation is:

1. The user performs an action in the POS frontend.
2. The frontend sends an HTTP request to the Flask backend.
3. CORS checks whether the frontend origin is permitted.
4. The Flask route receives the request.
5. The backend validates the incoming data.
6. The service or business logic processes the request.
7. The database performs the required CRUD operation.
8. The backend returns a JSON response with an appropriate HTTP status code.
9. The frontend displays the result to the user.

---

## 8. Key Learnings

- CRUD APIs provide the basic operations required to manage application data.
- HTTP methods such as GET, POST, PUT, PATCH, and DELETE are used for different API operations.
- API validation ensures that only correct and meaningful data is processed.
- CORS allows controlled communication between frontend and backend applications.
- Flask Blueprints help organize API routes.
- Appropriate HTTP status codes make API responses easier to understand.
- Validation should be performed on the backend even when frontend validation is available.

---

## 9. Conclusion

Through this learning task, I understood the fundamentals of CRUD APIs, API validation, and CORS using Flask. I learned how these concepts work together to build reliable backend services.

These concepts will be applied in the RET-CP-02 POS project to manage products, inventory, customer details, and transactions while ensuring valid data and secure cross-origin communication.

**Task Status:** Foundation / Learning Task Completed.
