# W1D4 – S1-T12: POS Transaction & Line Data Models

## Objective
To model the `txn` (Transaction header) and `txn_line` (Transaction lines) database tables from RET-CP-02 TDD Section 13 as validated Python classes.

## Implementation
- Created `pos/domain/models.py` implementing two dataclasses:
  - `Transaction` (`txn` header): `txn_id`, `store_id`, `till_id`, `cashier_id`, `business_date`, `status`, `subtotal`, `discount_total`, `tax_total`, `grand_total`, `offline`, and `synced_at`.
  - `TransactionLine` (`txn_line`): `txn_id`, `line_no`, `sku_id`, `qty`, `unit_price`, `line_discount_pct`, `tax_rate`, and `line_total`.
- Added input validation for allowed statuses (`open`, `completed`, `voided`, `partially_returned`, `returned`), GST tax rates (`5`, `12`, `18`, `28`), positive quantities (`>= 1`), and 1-based `line_no` sequencing.
- Used string normalization (`.strip().upper()`) for `sku_id`, `store_id`, and `till_id`.
- Used loops in `recalculate_totals()` to aggregate line totals and f-strings in `format_receipt()` to generate aligned transaction receipts.
- Wrote automated unit tests in `pos/tests/unit/test_models.py` covering Test Case `T-01` and validation rules.

## Testing
Created unit tests to verify:
- Exact calculation of `subtotal`, `discount_total`, `line_total`, `grand_total`, and `tax_total` matching TDD Test Case `T-01`.
- String normalization and default `offline` / `synced_at` field states.
- Rejection of invalid transaction statuses, zero quantities, and unsupported GST tax rates (`ValueError`).

## Test Results
- Total tests: 2
- Passed: 2
- Failed: 0

## Files Created
- day-tasks/W1D4/S1-T12/pos/domain/models.py
- day-tasks/W1D4/S1-T12/pos/tests/unit/test_models.py
- day-tasks/W1D4/S1-T12/pos/tests/unit/__init__.py
- day-tasks/W1D4/S1-T12/pos/tests/__init__.py
- day-tasks/W1D4/S1-T12/pos/domain/__init__.py
- day-tasks/W1D4/S1-T12/pos/__init__.py
- day-tasks/W1D4/S1-T12/README.md

## Pending Work
- Implement tender validation (`tenders.py`), discount approval checks (`discounts.py`), and return rules (`returns.py`) in upcoming sprint tasks.

## Conclusion
Successfully modeled and tested the RET-CP-02 `Transaction` and `TransactionLine` classes.