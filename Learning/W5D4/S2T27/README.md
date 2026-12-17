# S2-T27 – SQLAlchemy ORM Models & CRUD in Flask – POS Acceptance Test Automation

## Objective
Automate and verify the POS project acceptance tests for no-receipt returns, offline limits, reconciliation differences, and transaction void rules.

## Acceptance Criteria and Implementation

### T-05: No-Receipt Return Limit
- Verified the daily no-receipt return limit.
- Verified manager approval for refunds above the configured threshold.
- Verified rejection when the daily limit is exceeded.
- Existing test file: `pos/tests/unit/test_returns.py`

### T-06: Offline Limit
- Verified offline transactions within the configured limit.
- Verified rejection when the transaction limit is reached.
- Verified rejection when the offline time limit is reached.
- Existing test file: `pos/tests/unit/test_offline_limit.py`

### T-07: Reconciliation Difference
- Verified matching expected and actual amounts.
- Verified that reconciliation detects differences between expected and actual amounts.
- Existing test file: `pos/tests/unit/test_reconciliation.py`

### T-08: Transaction Void Rule
- Verified successful voiding of completed transactions.
- Verified that manager approval is required.
- Verified that transactions cannot be voided on a different business day.
- Existing test files:
  - `pos/tests/unit/test_sales.py`
  - `pos/tests/integration/test_transactions_api.py`

## Testing and Verification

Executed targeted unit and integration tests:

```bash
python -m pytest -v pos/tests/unit/test_returns.py pos/tests/unit/test_offline_limit.py pos/tests/unit/test_reconciliation.py pos/tests/unit/test_sales.py pos/tests/integration/test_transactions_api.py
```

Result: **34 passed**

Executed the complete project test suite:

```bash
python -m pytest -v
```

Result: **91 passed**

