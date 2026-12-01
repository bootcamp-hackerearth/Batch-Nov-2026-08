
# S1-T24 – RET-CP-02 Project Task
## Sync Deduplication (F-07)

### 1. Objective

Implement the Sync Deduplication algorithm (F-07) for the RET-CP-02 POS application.

The objective is to identify duplicate transactions, validate new transactions, and classify them as accepted or rejected.

### 2. Files Created or Updated

- `pos/sync/deduplication.py`
- `pos/tests/unit/test_sync.py`

### 3. Implementation Details

Implemented the pure function:

`deduplicate_sync_batch()`

The function accepts:
- Transactions in the incoming sync batch.
- Transaction lines.
- Transaction tenders.
- Existing transaction IDs.

### 4. Algorithm

1. Check whether the transaction ID already exists.
2. If it exists, classify the transaction as a duplicate.
3. Detect duplicate IDs within the same incoming batch.
4. Collect the transaction's lines and tenders.
5. Reject transactions without lines or tenders.
6. Calculate transaction totals using the existing `calculate_transaction_totals()` function.
7. Compare calculated totals with the transaction header.
8. Check whether the tender amount is sufficient.
9. Classify valid transactions as accepted.
10. Return accepted, duplicate, and rejected results.

### 5. Pure Function Design

The function:
- Does not access a database.
- Does not modify the input collections.
- Uses a local copy of existing transaction IDs.
- Returns results for a separate persistence layer to process.

Database insertion is not implemented inside this pure function. The actual database layer must handle inserting the transaction header, lines, and tenders in one database transaction.

### 6. Testing

Created seven unit tests:

1. Accept a new valid transaction.
2. Skip an existing transaction.
3. Reject a transaction with incorrect totals.
4. Reject a transaction without lines.
5. Reject a transaction without tenders.
6. Verify input data is not modified.
7. Detect duplicate transactions within the same batch.

### 7. Test Execution

Command:

`python -m pytest pos/tests/unit -v`

Result:

**24 passed**

All 24 unit tests passed successfully.

### 8. Learning Outcome

Implemented transaction deduplication using Python functions, sets, list comprehensions, conditional statements, and existing business logic.

Understood how to identify duplicate transactions and validate incoming offline transactions before database persistence.
