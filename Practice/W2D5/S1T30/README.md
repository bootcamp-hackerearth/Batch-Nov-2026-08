# S1-T30: No-Receipt Returns (F-04) & Tender Validation (F-05)

## Project
RET-CP-02 – POS & In-Store Transaction Management

## What Was Implemented

### 1. F-04: No-Receipt Returns (`pos/domain/returns.py`)
- Added a separate function `create_no_receipt_return()` for processing returns without a receipt.
- Validates that the customer's mobile number is provided.
- Checks that the refund amount is greater than zero.
- Enforces a maximum daily refund limit of ₹2,000 (200000 paise) per mobile number.
- Requires manager PIN approval for refunds above ₹1,000 (100000 paise).
- Records the manager ID and approval details when approval is provided.
- Rejects returns that exceed the daily refund limit or do not have the required manager approval.
- Preserved the existing receipt-based `create_return()` function.

### 2. F-05: Payment and Tender Validation (`pos/domain/tenders.py`)
- Supports four payment methods: Cash, Card, UPI and Gift Card.
- Validates that at least one tender is provided.
- Checks that tender amounts are positive and the total payment covers the bill amount.
- Calculates the amount due through non-cash payments and the cash change.
- Ensures that change is provided only for cash payments.
- Requires a payment gateway token for card transactions.
- Rejects full card numbers to avoid storing sensitive card information.
- Requires a gateway reference for UPI payments.
- Requires a gift card number and checks the available gift card balance.
- Rejects invalid payment methods and insufficient gift card balances.

### 3. Unit Testing
- Created `pos/tests/unit/test_returns.py` for F-04 validation.
- Updated `pos/tests/unit/test_tenders.py` with additional F-05 test cases.
- Tested valid returns, missing mobile numbers, manager approval and daily refund limits.
- Tested missing card tokens, full card number rejection and missing UPI references.
- Verified existing tender functionality after the changes.

**Test Results:**
- F-04 Returns: 5 tests passed.
- F-05 Tenders: 7 tests passed.
- Combined execution: 12 tests passed successfully.

Command used:

python -m unittest pos.tests.unit.test_returns pos.tests.unit.test_tenders -v




