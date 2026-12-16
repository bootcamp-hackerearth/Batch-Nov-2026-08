# W4D5 – S2-T15: POS Returns API

## 1. Objective

Implement REST API endpoints for processing customer returns in the Point of Sale (POS) application.

The implementation supports:
- Returns with an original transaction receipt.
- Returns without an original receipt.
- 30-day return policy validation.
- Return quantity validation.
- Daily no-receipt refund limits.
- Manager approval for refunds above ₹1,000.

## 2. Technologies Used

- Python 3.10
- Flask
- SQLAlchemy
- SQLite
- Pytest
- REST API

## 3. Files Modified

| File | Purpose |
|---|---|
| `pos/api/transactions.py` | Implements receipt and no-receipt return API endpoints. |
| `pos/database/models.py` | Defines the ReturnRecord database model. |

## 4. API Endpoints

### A. Return with Receipt

**Endpoint:**

`POST /api/v1/transactions/{txn_id}/returns`

**Request Body:**

```json
{
  "lines": [
    {
      "line_no": 1,
      "qty": 2
    }
  ],
  "refund_tender": "cash"
}
```

**Success Response:** HTTP 201

```json
{
  "return_id": "generated-return-id",
  "refund_amount": 120.00
}
```

**Validations:**
- Transaction must exist and be completed or partially returned.
- Return must be within 30 days of the sale date.
- Return quantity must be greater than zero.
- Returned quantity cannot exceed the purchased quantity after previous returns.
- Refund tender must be valid.

### B. Return Without Receipt

**Endpoint:**

`POST /api/v1/returns/no-receipt`

**Request Body:**

```json
{
  "mobile": "9876543210",
  "lines": [
    {
      "sku_id": "P101",
      "qty": 1,
      "unit_price": 60.00
    }
  ]
}
```

**Success Response:** HTTP 201

```json
{
  "return_id": "generated-return-id",
  "refund_amount": 60.00
}
```

**Validations:**
- Mobile number is required.
- Return quantity and refund amount must be valid.
- Daily no-receipt refund limit is ₹2,000 per mobile number.
- Manager approval is required for refunds above ₹1,000.
- Manager credentials are verified before approval.

## 5. Database Changes

Added the `ReturnRecord` SQLAlchemy model to store return information.

Important fields:
- `return_id`
- `original_txn_id`
- `mobile`
- `line_no`
- `sku_id`
- `qty_returned`
- `refund_amount`
- `refund_tender`
- `created_at`

The model supports both receipt and no-receipt return records.

## 6. HTTP Status Codes

| Status Code | Description |
|---|---|
| 201 | Return successfully created |
| 400 | Invalid request data |
| 403 | Daily limit reached or manager approval required |
| 404 | Transaction or return reference not found |
| 422 | Return quantity exceeds purchased quantity or return period expired |
| 500 | Internal server error |

## 7. Testing

Executed the following command to test the return functionality:

```bash
python -m pytest pos/tests/unit/test_returns.py pos/tests/integration/test_transactions_api.py -v
```

**Result:** 14 tests passed.

Executed the complete POS test suite:

```bash
python -m pytest pos/tests/ -v
```

**Result:** 79 tests passed.

## 8. Conclusion

Successfully implemented the S2-T15 POS return functionality with receipt and no-receipt return processing, return policy validations, manager approval, and database persistence.

The complete POS test suite passed with 79 tests.