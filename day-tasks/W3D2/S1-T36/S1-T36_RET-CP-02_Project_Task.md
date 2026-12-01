
# S1-T36 – RET-CP-02 Project Task

## Sprint Details

- **Sprint:** 1
- **Week:** 3
- **Day:** W3D2
- **Topic:** Dunder (Magic) Methods
- **Task ID:** S1-T36
- **Project:** RET-CP-02 – POS & In-Store Transaction Management

---

## 1. Objective

Implement the following POS project features:

- F-07: Synchronisation
- F-08: End-of-day Reconciliation

The objective is to synchronize offline transactions in batches and reconcile completed transactions, refunds, tenders, and change amounts for each till and business date.

## 2. F-07 – Synchronisation

### Requirement

When connectivity returns, the till should post queued transactions in batches of up to 500 to:

`POST /api/v1/sync`

### Implementation

Created:

`pos/sync/batch_sync.py`

Implemented the following functions:

**create_sync_batches()**
- Splits transactions into smaller batches.
- Supports a maximum batch size of 500.
- Rejects invalid batch sizes.
- Handles empty transaction lists.

**synchronize_in_batches()**
- Creates batches using `create_sync_batches()`.
- Submits each batch through a `post_batch` callback.
- Collects responses from each batch submission.

### Batch Examples

| Transactions | Number of Batches |
|---|---:|
| 300 | 1 |
| 500 | 1 |
| 750 | 2 |
| 1,200 | 3 |

### API Integration Status

The actual central API endpoint is not yet connected because the central API base URL is unavailable.

A callback-based submission mechanism is implemented and tested as a placeholder for the future HTTP integration.

## 3. F-08 – End-of-Day Reconciliation

### Requirement

For each till and business date:

Net Sales = Sum of Completed Transaction Grand Totals - Sum of Refunds

Net Tenders = Sum of Tender Amounts - Change Given

The two values must match for reconciliation to be balanced.

### Implementation

Created:

`pos/reports/reconciliation.py`

Implemented:

`reconcile_end_of_day()`

The function:

1. Selects completed transactions.
2. Groups transactions by till ID and business date.
3. Calculates total sales.
4. Includes receipt-based refunds.
5. Includes no-receipt refunds.
6. Calculates total tender amounts.
7. Subtracts change given.
8. Compares net sales and net tenders.
9. Returns the reconciliation status and difference.

### Reconciliation Output

The function returns:

- Till ID
- Business date
- Sales total
- Refund total
- Tender total
- Change given
- Net sales
- Net tenders
- Difference
- Balanced status

## 4. Model Updates

### Transaction Model

Updated:

`pos/domain/models.py`

Added:

`change_given: int = 0`

This stores the change amount returned to customers.

### NoReceiptReturn Model

Added:

- `till_id`
- `business_date`

These fields identify the till and business date associated with a no-receipt refund.

## 5. Offline Queue Updates

Updated:

- `pos/sync/offline_queue.py`
- `pos/sync/sync_service.py`

Changes:

- Store `change_given` in offline transaction data.
- Restore `change_given` when reconstructing transactions.
- Use a default value of zero for older queued transactions.

## 6. Tender Validation Update

Updated:

`pos/domain/tenders.py`

Added `change_given` to the tender validation result.

This makes the calculated change amount available for transaction storage and reconciliation.

## 7. Unit Testing

Created:

- `pos/tests/unit/test_batch_sync.py`
- `pos/tests/unit/test_reconciliation.py`

### Test Results

| Test File | Result |
|---|---:|
| test_batch_sync.py | 7/7 passed |
| test_reconciliation.py | 4/4 passed |
| Complete POS unit test suite | 77/77 passed |

### Scenarios Tested

**Synchronisation**
- Empty transaction list
- Transactions within one batch
- Transactions split into multiple batches
- Maximum batch size validation
- Batch submission callback
- Multiple batch responses

**Reconciliation**
- Balanced transaction
- Receipt-based refund
- No-receipt refund
- Missing till ID or business date

## 8. Concepts Applied

- Python functions
- List slicing
- Callback functions
- Dictionaries
- Dataclasses
- Date handling
- SQLite offline storage
- Transaction reconciliation
- Unit testing with pytest
- Exception handling

## 9. Final Outcome

Successfully implemented the batch preparation and callback-based submission mechanism for F-07 and the end-of-day reconciliation logic for F-08.

Both receipt-based and no-receipt refunds are included in reconciliation.

The complete POS unit test suite passed successfully with **77/77 tests**.

**Pending enhancement:** Connect the batch submission callback to the actual `POST /api/v1/sync` central API when the API URL and integration details become available.
