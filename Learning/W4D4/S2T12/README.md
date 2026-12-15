# S2-T12 – SQL DDL and Transaction API

## 1. Objective

Implement a Flask API to create completed POS sales and store transaction details in an SQLite database using SQLAlchemy.

## 2. Technologies Used

- Python
- Flask
- SQLAlchemy
- SQLite
- Pytest

## 3. Files Created

| File | Purpose |
|---|---|
| `pos/database/connection.py` | Database connection and table creation |
| `pos/api/app.py` | Flask application |
| `pos/api/transactions.py` | Transaction creation API |
| `pos/tests/integration/test_transactions_api.py` | API integration tests |

## 4. Database Tables

Three tables are used:

- `txn` – Stores transaction details.
- `txn_line` – Stores product and quantity details.
- `tender` – Stores payment details.

Database file: `pos_transactions.db`

## 5. API Endpoint

**Method:** POST

**URL:** `/api/v1/transactions`

**Header:**
`Idempotency-Key: <transaction UUID>`

### Sample Request

```json
{
  "lines": [
    {
      "sku_id": "P101",
      "qty": 2,
      "unit_price": "60.00",
      "tax_rate": 18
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

### Expected Responses

| Status Code | Description |
|---|---|
| 201 | Transaction created |
| 200 | Duplicate transaction |
| 400 | Invalid request |
| 403 | Discount needs approval |
| 422 | Tender amount mismatch |

## 6. How to Run

Create the database tables:

```bash
python -c "from pos.database.connection import create_tables; create_tables()"
```

Start the Flask application:

```bash
python -m pos.api.app
```

## 7. Run Tests

Run API integration tests:

```bash
python -m pytest pos/tests/integration/test_transactions_api.py -v
```

Run all POS tests:

```bash
python -m pytest pos/tests -v
```

## 8. Test Results

- Transaction creation: 201
- Duplicate transaction: 200
- Tender mismatch: 422
- Discount approval required: 403
- Invalid request: 400
- API integration tests: 5 passed
- Full POS test suite: 78 passed

## 9. Current Limitation

Manager PIN verification and successful manager-approved discount processing are not implemented yet. Discounts above the cashier limit currently return 403.

## 10. Conclusion

The transaction API successfully creates completed sales, validates tender totals, prevents duplicate transaction creation, and stores transaction, product-line, and payment details in SQLite.