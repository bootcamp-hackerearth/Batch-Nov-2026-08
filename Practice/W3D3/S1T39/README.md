# S1-T39 – RET-CP-02 Project Task

## Project
**POS & In-Store Transaction Management**

## Sprint
Sprint 1 – W3D3: Generators & the Requests Library

## Objective
Implement transaction voiding, discount validation, and the return period rules in the POS application.

## Features Implemented

### 1. R-01 – Line Discount Limit
- Cashier can apply a maximum 10% line discount without approval.
- Discounts above 10% are rejected.
- Implemented in `pos/domain/discounts.py`.

### 2. R-02 – Total Discount Limit
- Cashier can apply a maximum 15% total discount.
- Discounts above 15% are rejected.
- Implemented in `pos/domain/discounts.py`.

### 3. R-03 – Return Window
- Products can be returned within 30 days from the sale business date.
- Returns after 30 days are rejected.
- Implemented in `pos/domain/returns.py`.

### 4. F-09 – Transaction Void
- Only completed transactions can be voided.
- Transactions can only be voided on the same business day.
- Manager ID is required.
- Transaction status changes to `voided`.
- Implemented in `pos/domain/sales.py`.

## Files Created or Updated

| File | Purpose |
|---|---|
| `pos/domain/discounts.py` | Line and total discount validation |
| `pos/domain/returns.py` | Return window validation |
| `pos/domain/sales.py` | Transaction void functionality |
| `pos/tests/unit/test_discounts.py` | Discount tests |
| `pos/tests/unit/test_returns.py` | Return window tests |
| `pos/tests/unit/test_sales.py` | Transaction void tests |
| `pos/tests/unit/test_models.py` | Corrected existing model tests |
| `pos/tests/unit/test_tenders.py` | Corrected existing tender test |

## Testing

Command used:

```bash
python -m unittest discover -s pos/tests/unit -v
```

**Result: 35 tests passed.**

All existing and newly added unit tests passed successfully.

## Pending Work / Limitations
- Actual manager PIN authentication is not implemented in transaction voiding.
- Saving a void approval in the ApprovalLog is pending.
- API integration and additional integration testing are pending.
- Generators and Requests library concepts were not required by the specific project features implemented in this task.

## Conclusion

The discount limits, 30-day return window, and same-day transaction void functionality have been implemented and tested successfully. The existing POS unit test suite also runs successfully.