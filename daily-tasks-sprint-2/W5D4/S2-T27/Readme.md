# W5D4 – S2-T27: SQLAlchemy ORM Models & CRUD in Flask – RET-CP-02 Project Task

## Objective
Implement and automate the RET-CP-02 POS acceptance tests using pytest or Postman. This task focuses on validating no-receipt limits, offline transaction limits, reconciliation differences, and transaction void rules.

## Acceptance Tests

### T-05: No-Receipt Limit
- Test transactions where the customer does not request a receipt.
- Verify that the system enforces the configured no-receipt transaction limit.
- Confirm that transactions within the allowed limit are accepted.
- Confirm that transactions exceeding the configured limit are rejected according to the project requirements.

### T-06: Offline Limit
- Test POS transactions when the system is offline.
- Verify that the system allows offline transactions only within the configured limits.
- Check the offline transaction count limit and offline duration limit.
- Confirm that transactions beyond the permitted offline limit are rejected.
- Verify that the system handles the transition back to online mode correctly.

### T-07: Reconciliation Difference
- Test end-of-day reconciliation for a store and till.
- Compare the expected transaction total with the actual tender or payment total.
- Verify that the system identifies and reports any reconciliation difference.
- Test both matching and mismatching totals.
- Confirm that the reconciliation result is returned correctly.

### T-08: Void Rule
- Test the transaction void functionality.
- Verify that a transaction can be voided only when it satisfies the project's void rules.
- Confirm that valid void requests are accepted.
- Confirm that invalid void requests are rejected.
- Verify that the transaction status and related records are updated correctly.

## Implementation Steps

1. Review the RET-CP-02 TDD and identify the exact business rules for T-05, T-06, T-07, and T-08.
2. Identify the API endpoints and request/response formats used for each acceptance test.
3. Prepare the required test data, including stores, tills, transactions, tenders, and transaction timestamps.
4. Implement automated tests using pytest or Postman.
5. Cover both positive and negative scenarios for each acceptance test.
6. Execute the test cases and verify the actual API responses against the expected results.
7. Fix any implementation issues and rerun the tests.

## Suggested Test Scenarios

| Test ID | Scenario | Expected Result |
|---|---|---|
| T-05 | No-receipt transaction within the allowed limit | Transaction accepted |
| T-05 | No-receipt transaction exceeds the allowed limit | Transaction rejected |
| T-06 | Offline transactions within configured limits | Transactions accepted |
| T-06 | Offline transaction count or duration exceeds the limit | Transaction rejected |
| T-07 | Expected and actual totals match | No reconciliation difference |
| T-07 | Expected and actual totals do not match | Difference identified and reported |
| T-08 | Valid transaction void request | Void accepted |
| T-08 | Transaction void request violates the void rule | Void rejected |

## Tools and Technologies
- Python
- Flask
- Flask-SQLAlchemy
- MySQL
- Pytest or Postman
- Visual Studio Code

## Expected Outcome
- Automated acceptance tests are created for T-05, T-06, T-07, and T-08.
- Positive and negative scenarios are covered.
- API responses are validated against the RET-CP-02 requirements.
- Test results are documented.
- The POS application correctly enforces the specified business rules.

## Deliverables
- Automated test scripts using pytest or Postman.
- Test data required for the four acceptance tests.
- Test execution results.
- Updated project implementation, if any issues are identified.

