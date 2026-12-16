# S2-T18 – SQL Aggregates & Grouping / POS API Enhancements

## Overview

This task enhances the existing RET-CP-02 Point of Sale (POS) project with transaction voiding and offline transaction synchronization APIs.

## Features Implemented

### 1. Void Transaction API

**Endpoint:** `POST /api/v1/transactions/{txn_id}/void`

- Allows a manager to void a completed transaction.
- Requires manager ID and PIN.
- Only transactions from the current business day can be voided.
- Records manager approval details.
- Returns appropriate error responses for invalid credentials and business rule violations.

### 2. Offline Transaction Sync API

**Endpoint:** `POST /api/v1/sync`

- Accepts offline transactions through a JSON request.
- Supports a maximum batch size of 500 transactions.
- Identifies duplicate transaction IDs.
- Validates transaction totals.
- Saves accepted transactions and their product lines.
- Saves payment details when provided.
- Returns accepted, duplicate, and rejected transaction details.

## Files Updated

- `pos/api/transactions.py` – Added void and sync API endpoints.
- `pos/domain/sales.py` – Added transaction voiding logic.
- `pos/tests/integration/test_transactions_api.py` – Added API integration tests.

## Testing

Executed the complete POS test suite:

```bash
python -m pytest pos/tests -v
```

**Result: 85 tests passed.**

Integration tests cover successful voiding, invalid manager credentials, previous-day transactions, successful sync, batch-size validation, and incorrect transaction totals.

## Known Limitation

The sync API currently accepts offline transactions through the request body. Direct retrieval and removal of queued transactions from the local SQLite offline queue are not yet integrated.

## Completion Status

- Transaction void API implemented.
- Manager authorization implemented.
- Same-business-day validation implemented.
- Offline sync API implemented.
- Batch limit and duplicate validation implemented.
- Integration tests completed.
- Full POS test suite passed (85 tests).

**Branch:** `Gokul-Sprint2`

**Project:** RET-CP-02 – POS & In-Store Transaction Management