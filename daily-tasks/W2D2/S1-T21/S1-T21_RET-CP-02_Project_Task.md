
# S1-T21 – RET-CP-02 Project Task
## Tender Validation (F-05)

### 1. Objective

Implement and verify the Tender Validation (F-05) algorithm as a pure Python function, following TDD Section 15.

### 2. Files Used

- `pos/domain/models.py`
- `pos/domain/tenders.py`
- `pos/tests/unit/test_tenders.py`

### 3. Tender Model

The Tender dataclass contains:

- `txn_id` – Transaction ID
- `seq` – Tender sequence number
- `method` – Payment method (cash, card, UPI, etc.)
- `amount` – Tender amount in paise
- `reference` – Optional payment reference

### 4. Algorithm Implementation

Implemented the function:

`validate_tenders(grand_total, tenders)`

The function performs these steps:

1. Calculate the sum of all tender amounts.
2. Reject insufficient payment with `ValueError("tendershort")`.
3. Calculate the total non-cash tender amount.
4. Calculate cash due by subtracting non-cash payments from the grand total.
5. Calculate change when cash received exceeds cash due.
6. Validate that the final payment after change equals the grand total.
7. Return the payment details and validation status.

### 5. Pure Function

The function is pure because it:

- Uses the provided inputs for calculations.
- Does not modify the original tender list.
- Does not access a database or external services.
- Does not write to files.
- Returns the calculated result.

### 6. Unit Testing

The following scenarios were tested:

- Exact cash payment.
- Cash payment with change.
- Mixed cash and card payment.
- Insufficient tender rejection.
- Exact card payment.
- Multiple non-cash tenders.
- Original tender list remains unchanged.

### 7. Test Execution

Command:

`python -m pytest pos/tests/unit -v`

**Result:** All unit test cases passed successfully.

### 8. Conclusion

The Tender Validation (F-05) algorithm was reviewed, reused, and verified against the TDD Section 15 requirements. Additional tests were added to check multiple non-cash payments and ensure that the input tender list remains unchanged.
