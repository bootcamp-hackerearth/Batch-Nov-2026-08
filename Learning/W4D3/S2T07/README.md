# W4D3 – CRUD APIs, Validation & CORS

## S2-T07 – Foundation / Learning Task

### 1. CRUD APIs

CRUD stands for:

- **Create (POST):** Create a new record.
- **Read (GET):** Retrieve existing records.
- **Update (PUT/PATCH):** Modify existing records.
- **Delete (DELETE):** Remove permitted records.

**POS Example:** Create a transaction, view transaction details, update an open transaction, or delete a permitted draft record.

### 2. API

API stands for Application Programming Interface. It allows the frontend and backend to communicate through requests and responses.

### 3. Validation

Validation checks whether the incoming data is correct before processing or saving it.

**POS Examples:**
- Quantity must be at least 1.
- Payment method must be valid.
- Tender amount must match the transaction total.

### 4. CORS

CORS stands for Cross-Origin Resource Sharing.

It controls whether a frontend running on one origin can access a backend running on another origin through the browser.

Flask package: `flask-cors`

### 5. Important Flask Features

| Feature | Purpose |
|---|---|
| Blueprint | Organizes API routes |
| `request.get_json()` | Reads JSON request data |
| `jsonify()` | Returns JSON responses |
| `@route()` | Defines API endpoints |
| SQLAlchemy | Handles database operations |
| pytest | Tests API functionality |

### 6. Common HTTP Status Codes

- 200 – Successful request
- 201 – Record created
- 400 – Bad request
- 401 – Unauthorized
- 403 – Forbidden
- 404 – Record not found
- 422 – Validation or business rule failure
- 500 – Internal server error

### 7. RET-CP-02 POS Application

When a cashier creates a transaction:

1. Frontend sends a POST request.
2. Flask receives the JSON data.
3. Backend validates the input.
4. POS business rules are checked.
5. Transaction, transaction lines and tenders are saved.
6. Backend returns a response.

### 8. Conclusion

CRUD APIs manage POS data, validation prevents incorrect data from being processed, and CORS controls browser access between different origins.

**Task:** S2-T07 – Foundation / Learning Task  
**Topic:** W4D3 – CRUD APIs, Validation & CORS