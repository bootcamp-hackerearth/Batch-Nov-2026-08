# W4D5 – S2-T15: RET-CP-02 Project Task
## SQL DML, Queries & Transactions

### 1. Objective

Implemented the SQL DML, Queries, and Transactions-related project functionality in the RET-CP-02 (POS & In-Store Transaction Management) application to handle receipt-based and no-receipt returns.

### 2. Project Implementation

Implemented the following API endpoints:

#### 2.1 Receipt-Based Returns

**Endpoint:** `POST /api/v1/transactions/{txn_id}/returns`

- Implemented return functionality against an existing sales receipt.
- Validated the transaction ID and returned items.
- Checked the requested return quantity against the originally sold quantity.
- Applied the 30-day return eligibility rule.
- Prevented invalid return requests from being processed.

#### 2.2 No-Receipt Returns

**Endpoint:** `POST /api/v1/returns/no-receipt`

- Implemented return functionality without an original sales receipt.
- Applied the required return policy validations.
- Checked the daily return limit.
- Integrated PIN-based approval requirements where applicable.
- Handled restricted return requests according to the project requirements.

### 3. Validation and Error Handling

Implemented the required validation scenarios based on TDD Section 14.

| Status Code | Scenario |
|---|---|
| 422 Unprocessable Entity | Return quantity exceeds the originally sold quantity. |
| 422 Unprocessable Entity | Return request is older than the permitted 30-day period. |
| 403 Forbidden | No-receipt return limit has been reached. |
| 403 Forbidden | Required PIN approval is missing or invalid. |

### 4. Key Concepts Applied

- SQL DML operations for managing return records.
- SELECT queries to retrieve original transaction and item details.
- INSERT operations to record return transactions.
- UPDATE operations for relevant inventory and transaction data.
- Database transactions to maintain data consistency.
- Validation of return quantities and eligibility periods.
- API error handling using appropriate HTTP status codes.
- POS return policies and business rules.

### 5. Expected API Behaviour

The receipt-based return API validates the requested items against the original transaction and ensures that the return quantity does not exceed the quantity sold. It also checks whether the transaction is within the permitted 30-day return period.

The no-receipt return API processes returns without an original receipt while enforcing the daily return limit and required PIN approval rules.

Invalid return requests are rejected with the appropriate HTTP status codes.

### 6. Key Learnings

- Understood how SQL DML operations support return processing.
- Learned how to retrieve original sales information for validating returns.
- Applied quantity and date-based validation rules.
- Understood how to enforce return limits and PIN approval requirements.
- Learned the importance of database transactions in maintaining data consistency.
- Applied SQL and API concepts to real-world POS return workflows.

### 7. Conclusion

Completed the RET-CP-02 project task for SQL DML, Queries, and Transactions by working on receipt-based and no-receipt return functionality, applying the required business validations, and handling errors according to TDD Section 14.

**Task:** W4D5 – S2-T15  
**Project:** RET-CP-02 – POS & In-Store Transaction Management

**Endpoints:**
- `POST /api/v1/transactions/{txn_id}/returns`
- `POST /api/v1/returns/no-receipt`