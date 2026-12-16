# S2-T21 – POS End-of-Day Reconciliation API

## Objective
Implement an API endpoint to perform end-of-day reconciliation for the POS system using store ID, till ID, and business date.

## API Details

**Method:** GET

**Endpoint:**
```text
/api/v1/reconciliation?store_id=S001&till_id=T01&date=2026-12-16
```

**Query Parameters:**
- `store_id` – Store identifier.
- `till_id` – Till identifier.
- `date` – Business date in YYYY-MM-DD format.

## Implementation

Implemented the reconciliation endpoint in `pos/api/transactions.py`.

The endpoint:
1. Validates the configured store and till IDs.
2. Validates the business date.
3. Retrieves completed transactions for the selected store, till, and date.
4. Retrieves related tender records.
5. Retrieves receipt-based refunds created on the selected date.
6. Uses the existing `reconcile_day()` function to calculate the expected amount, actual amount, and difference.
7. Returns an exception when the reconciliation difference is non-zero.

## Response Example

**HTTP 200**
```json
{
  "difference": "50.00",
  "exceptions": [
    {
      "type": "reconciliation_difference",
      "difference": "50.00"
    }
  ]
}
```

**HTTP 404**
```json
{
  "error": "Unknown store or till"
}
```

**HTTP 400**

Returned when the date is missing or has an invalid format.

## Testing

Added integration tests in:

`pos/tests/integration/test_transactions_api.py`

Test scenarios:
- Successful reconciliation.
- Unknown store returns 404.
- Unknown till returns 404.
- Invalid date returns 400.
- Reconciliation difference of ₹50 returns an exception.

**Test Results:**
- Integration tests: 17 passed.
- Complete POS test suite: 90 passed.

## Known Limitation

Change is currently treated as zero because the existing database does not store a separate change amount.

No-receipt returns are not included in store/till reconciliation because they do not have an original transaction reference.

## Status

Implementation and testing completed. Ready for Git commit and push.