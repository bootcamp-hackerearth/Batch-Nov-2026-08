# Flask Basics & HTTP Essentials


### 1. Objective

The objective of this task is to understand Flask basics and HTTP methods by creating a small Flask API.

### 2. Tools Used

- Python
- Flask
- Postman
- Visual Studio Code

### 3. Project Structure

```text
S2T02/
│
├── app.py
└── README.md
```

### 4. Flask Application

Created a Flask application using `Flask(__name__)`.

Implemented the following endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Display Hello Flask message |
| GET | `/products` | Retrieve all products |
| POST | `/products` | Add a new product |

### 5. GET Endpoint

The GET endpoint returns the available products in JSON format.

Sample response:

```json
{
    "status": "success",
    "data": [
        {"id": 1, "name": "Rice", "price": 60},
        {"id": 2, "name": "Sugar", "price": 45},
        {"id": 3, "name": "Milk", "price": 30}
    ]
}
```

Status code: `200 OK`

### 6. POST Endpoint

The POST endpoint accepts product details through a JSON request body.

Sample request:

```json
{
    "name": "Bread",
    "price": 40
}
```

Successful response:

```json
{
    "status": "success",
    "message": "Product added successfully",
    "data": {
        "id": 4,
        "name": "Bread",
        "price": 40
    }
}
```

Status code: `201 Created`

### 7. Input Validation

The application checks the product name and price before adding a product.

| Test case | Expected status |
|---|---|
| Valid product details | 201 Created |
| Missing product name | 400 Bad Request |
| Negative product price | 400 Bad Request |
| Missing JSON body | 400 Bad Request |

### 8. Postman Testing

Tested the GET and POST endpoints using Postman.

The following test cases were performed:

1. Retrieve all products.
2. Add a valid product.
3. Submit a product without a name.
4. Submit a product with a negative price.
5. Submit a request without a JSON body.

All the above test cases returned the expected responses.

