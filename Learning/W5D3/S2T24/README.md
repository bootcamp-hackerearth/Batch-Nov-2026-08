# S2-T24 – POS Acceptance Tests

## 1. Objective

Automate acceptance tests for important RET-CP-02 Point of Sale (POS) transaction scenarios using Python and pytest.

## 2. Acceptance Test Scenarios

### T-01: Discount and Tax Calculation

**Test file:** `pos/tests/unit/test_totals.py`

- Verify transaction subtotal.
- Verify 10% line discount.
- Verify tax calculation.
- Verify final grand total.

**Expected result:** Discount, tax, and grand total are calculated correctly.

**Status:** Passed.

### T-02: Tender Mismatch

**Test file:** `pos/tests/unit/test_tenders.py`

- Verify that a tender amount below the transaction total is rejected.
- Verify that a non-cash tender exceeding the transaction total is rejected.
- Verify valid cash and card payments.

**Expected result:** Invalid tender combinations raise `ValueError`.

**Status:** Passed.

### T-03: Duplicate Sync

**Test file:** `pos/tests/unit/test_deduplication.py`

- Detect duplicate transaction IDs.
- Reject transactions with missing transaction IDs.
- Reject batches exceeding 500 transactions.

**Expected result:** Duplicate and invalid transactions are handled correctly.

**Status:** Passed.

### T-04: Return Quantity Limit

**Test file:** `pos/tests/unit/test_returns.py`

- Verify that a customer cannot return more items than originally purchased.
- Verify that invalid return quantities raise `ValueError`.

**New test added:** `test_return_quantity_limit`

**Expected result:** Returning 3 items when only 2 were purchased is rejected.

**Status:** Passed.

## 3. Implementation Summary

- Used existing POS domain logic.
- Reused existing unit tests wherever coverage was already available.
- Added one new acceptance test for the return quantity limit.
- Used Python `unittest` assertions with pytest as the test runner.
- Avoided unnecessary changes to existing POS functionality.

## 4. Test Execution

Run individual tests:

```bash
python -m pytest pos/tests/unit/test_totals.py -v
python -m pytest pos/tests/unit/test_tenders.py -v
python -m pytest pos/tests/unit/test_deduplication.py -v
python -m pytest pos/tests/unit/test_returns.py -v
```

Run the complete test suite:

```bash
python -m pytest -v
```

## 5. Final Test Results

| Test File | Tests Passed |
|---|---:|
| test_totals.py | 2 |
| test_tenders.py | 7 |
| test_deduplication.py | 3 |
| test_returns.py | 9 |
| Complete POS test suite | 91 |

**Final result: 91 passed, 0 failed.**

## 6. Files Modified

- `pos/tests/unit/test_returns.py`

Other acceptance scenarios were already covered by existing tests.

## 7. Completion Summary

S2-T24 acceptance testing was implemented and verified successfully. All four required POS scenarios passed, and the complete existing test suite passed without failures.

## 8. Open Issues

No known test failures in the verified test suite.

## 9. Evidence

Capture terminal screenshots showing:

1. T-01 test execution.
2. T-02 test execution.
3. T-03 test execution.
4. T-04 test execution.
5. Complete test suite showing `91 passed`.

## 10. Git Details

**Branch:** `Gokul-Sprint2`

**Commit and push:** To be completed and verified.
