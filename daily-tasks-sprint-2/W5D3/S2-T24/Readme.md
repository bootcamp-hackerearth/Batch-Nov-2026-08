# W5D3 – Subqueries & Correlated Subqueries
## S2-T24 – RET-CP-02 Project Task

## 1. Objective

Automate the acceptance tests for the RET-CP-02 POS and in-store transaction management application using Pytest or Postman.

The task focuses on validating discount and tax calculations, tender amount validation, duplicate offline transaction synchronization and return quantity limits.

## 2. Acceptance Tests

### T-01: Discount and Tax Example

**Purpose:** Verify that discount and tax calculations are applied correctly during a transaction.

**Test scenarios:**
- Verify the item subtotal.
- Verify the discount amount.
- Verify the taxable amount after discount, according to the configured tax rules.
- Verify the tax calculation.
- Verify the final grand total.

**Expected result:** The transaction should calculate the discount, tax and final amount correctly.

### T-02: Tender Mismatch

**Purpose:** Verify that the system validates the tender amount against the transaction grand total.

**Test scenarios:**
- Submit a transaction with the correct tender amount.
- Submit a transaction with a tender amount lower than the grand total.
- Submit a transaction with a tender amount greater than the grand total, where exact tender matching is required.

**Expected result:** The system should accept valid tender details and reject mismatched tender amounts according to the TDD validation rules.

### T-03: Duplicate Sync

**Purpose:** Verify that duplicate offline transactions are not processed more than once during synchronization.

**Test scenarios:**
- Submit an offline transaction for synchronization.
- Submit the same transaction again using the same transaction ID.
- Verify that duplicate transaction records are not created.

**Expected result:** The system should process the transaction only once and handle repeated synchronization requests safely.

### T-04: Return Quantity Limit

**Purpose:** Verify that customers cannot return more items than they originally purchased.

**Test scenarios:**
- Return a quantity within the originally purchased quantity.
- Attempt to return a quantity greater than the sold quantity.
- Verify that the system validates the return quantity.

**Expected result:** Valid return quantities should be accepted. A return quantity exceeding the sold quantity should be rejected with HTTP 422.

## 3. Automation Using Pytest or Postman

Acceptance tests can be automated using either of the following tools:

**Pytest**
- Write automated API test cases using Python.
- Send requests to the application endpoints.
- Validate HTTP status codes and response bodies.
- Verify database changes where required.

**Postman**
- Create API requests for each acceptance test.
- Add test scripts to validate status codes and response values.
- Use environment variables for API base URLs and test data.
- Run the collection to execute all acceptance tests.

## 4. Acceptance Test Summary

| Test ID | Scenario | Expected Result |
|---|---|---|
| T-01 | Discount and tax example | Correct discount, tax and grand total |
| T-02 | Tender mismatch | Reject invalid tender amount |
| T-03 | Duplicate sync | Prevent duplicate transaction processing |
| T-04 | Return quantity limit | Reject return quantity exceeding sold quantity |

## 5. Key Learnings

- Understood how to automate acceptance tests for a POS application.
- Learned to validate discount and tax calculations.
- Practised testing tender amount validation.
- Understood duplicate transaction prevention during offline synchronization.
- Learned to validate return quantities against original sale quantities.
- Practised API testing using Pytest or Postman.
- Understood the importance of automated testing for transaction accuracy and reliability.

## 6. Conclusion

This task focuses on automating four important acceptance tests in the RET-CP-02 POS application. These tests help verify transaction calculations, payment validation, duplicate synchronization prevention and return quantity restrictions. Automated testing helps improve application reliability and ensures that important retail business rules work correctly.