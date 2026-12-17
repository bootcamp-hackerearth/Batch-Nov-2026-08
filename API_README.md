# RET-CP-08 – POS REST API Documentation

## 1. Overview

The Retail POS REST API provides endpoints for managing in-store transactions and central POS operations.

It is developed using Flask and SQLAlchemy, with MySQL as the central database. The API supports transaction creation, returns, void operations, offline synchronization, and end-of-day reconciliation.

## 2. Technology Stack

- Python
- Flask
- Flask-SQLAlchemy
- Flask-Migrate
- SQLAlchemy
- MySQL
- PyMySQL
- SQLite
- Pytest
- Postman

## 3. Environment Setup

The application uses environment variables to store sensitive configuration.

Create a `.env` file in the project root.

Example:

```env
DATABASE_URL=mysql+pymysql://username:password@localhost:3306/retail_pos_db
SECRET_KEY=your-secret-key
```

Replace the example values with your local database credentials and secret key.

**Security:**
- Do not commit `.env` to GitHub.
- Ensure `.env` is included in `.gitignore`.
- Never expose database credentials or secret keys.

## 4. Installation

Navigate to the project root:

```bash
cd Batch-Nov-2026-08
```

Install project dependencies:

```bash
pip install -r requirements.txt
```

## 5. Database Configuration

The application connects to the MySQL database:

```text
Database: retail_pos_db
```

The following tables are managed through Flask-Migrate:

| Table | Purpose |
|---|---|
| txn | Stores transaction details |
| txn_line | Stores transaction line items |
| tender | Stores payment details |
| approval_log | Stores manager approval records |
| return_line | Stores receipt return details |
| no_receipt_return | Stores no-receipt return records |

## 6. Database Migrations

Flask-Migrate, built on Alembic, manages database schema changes.

### View migration history

```bash
flask --app "pos.api:create_app" db history
```

### Check current migration

```bash
flask --app "pos.api:create_app" db current
```

### Generate a new migration

After modifying SQLAlchemy models:

```bash
flask --app "pos.api:create_app" db migrate -m "describe changes"
```

### Apply migrations

```bash
flask --app "pos.api:create_app" db upgrade
```

## 7. Running the API Server

Start the Flask development server:

```bash
flask --app "pos.api:create_app" run
```

The API will be available at:

```text
http://127.0.0.1:5000
```

Keep the server running while testing API requests.

## 8. API Endpoints

Base URL:

```text
http://127.0.0.1:5000/api/v1
```

| Method | Endpoint | Description |
|---|---|---|
| POST | `/transactions` | Create a new transaction |
| POST | `/transactions/{txn_id}/returns` | Process a receipt-based return |
| POST | `/returns/no-receipt` | Process a return without receipt |
| POST | `/transactions/{txn_id}/void` | Void a transaction |
| POST | `/sync` | Synchronize offline transactions |
| GET | `/reconciliation` | Generate an end-of-day reconciliation report |

## 9. API Request Details

### 9.1 Create Transaction

**Endpoint:**

```http
POST /api/v1/transactions
```

Required header:

```text
Content-Type: application/json
Idempotency-Key: <valid-UUID>
```

Sample request:

```json
{
  "cashier_id": "CASHIER001",
  "lines": [
    {
      "sku_id": "RICE001",
      "qty": 2,
      "unit_price": "60.00",
      "line_discount_pct": 0,
      "tax_rate": 5
    }
  ],
  "tenders": [
    {
      "method": "cash",
      "amount": "120.00"
    }
  ]
}
```

The API validates transaction lines, discounts, payment methods, and tender amounts before creating the transaction.

### 9.2 Receipt-Based Return

**Endpoint:**

```http
POST /api/v1/transactions/{txn_id}/returns
```

Sample request:

```json
{
  "lines": [
    {
      "line_no": 1,
      "qty": 1
    }
  ],
  "refund_tender": {
    "method": "cash"
  }
}
```

The API validates the original transaction, return quantity, and 30-day return window.

### 9.3 No-Receipt Return

**Endpoint:**

```http
POST /api/v1/returns/no-receipt
```

Sample request:

```json
{
  "mobile": "9876543210",
  "lines": [
    {
      "sku_id": "RICE001",
      "qty": 2,
      "unit_price": "100.00"
    }
  ]
}
```

The API checks the daily return limit and manager approval requirements.

### 9.4 Void Transaction

**Endpoint:**

```http
POST /api/v1/transactions/{txn_id}/void
```

Sample request structure:

```json
{
  "manager_id": "MANAGER001",
  "manager_pin": "<manager-pin>",
  "reason_code": "damaged"
}
```

The API validates manager authorization and transaction eligibility before voiding.

### 9.5 Synchronize Offline Transactions

**Endpoint:**

```http
POST /api/v1/sync
```

Sample request structure:

```json
{
  "transactions": []
}
```

The API accepts batches of up to 500 transactions and reports accepted, duplicate, and rejected transactions.

### 9.6 End-of-Day Reconciliation

**Endpoint:**

```http
GET /api/v1/reconciliation?store_id=S001&till_id=T01&date=2026-12-17
```

Required query parameters:

- `store_id`
- `till_id`
- `date`

The API generates reconciliation information, including differences and exceptions.

## 10. Postman Collection

The Postman collection is available at:

```text
postman/POS_API_Collection.json
```

### Import and execute

1. Open Postman.
2. Select Import.
3. Choose `POS_API_Collection.json`.
4. Open the imported collection.
5. Configure collection variables.
6. Start the Flask server.
7. Execute individual requests or use Collection Runner.

### Collection Variables

| Variable | Purpose |
|---|---|
| base_url | Flask API base URL |
| txn_id | Transaction UUID |
| manager_id | Manager identifier |
| manager_pin | Local manager PIN |
| store_id | Store identifier |
| till_id | Till identifier |
| business_date | Business date |

Keep actual manager credentials private.

## 11. Automated Testing

The project uses Pytest for automated testing.

Run all tests:

```bash
python -m pytest -v
```

Run tests with coverage:

```bash
python -m pytest --cov=pos --cov-report=term-missing
```

Review the test results to identify passed and failed test cases.

## 12. Security and Validation

The API includes:

- UUID-based transaction identification.
- Idempotency validation.
- Request payload validation.
- Manager authorization for restricted operations.
- Discount limit validation.
- Return quantity and eligibility validation.
- Environment-based configuration for sensitive values.

## 13. Expected HTTP Status Codes

| Status Code | Meaning |
|---|---|
| 200 | Request successful |
| 201 | Resource created successfully |
| 400 | Invalid request |
| 403 | Authorization or business rule restriction |
| 404 | Resource not found |
| 422 | Validation or business rule error |
| 500 | Internal server error |

## 14. Conclusion

The POS REST API provides transaction management, return processing, manager-authorized void operations, offline synchronization, and end-of-day reconciliation.

Flask-Migrate manages database schema changes, environment variables protect sensitive configuration, and Postman and Pytest support API testing.