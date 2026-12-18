# W5D1 – S2-T18: RET-CP-02 Project Task

## SQL Aggregates & Grouping

### 1. Objective

Implemented the SQL Aggregates & Grouping-related project functionality in the RET-CP-02 (POS & In-Store Transaction Management) application, focusing on completed sale cancellation and offline transaction synchronization.

### 2. Project Implementation

Implemented the following API endpoints:

#### 2.1 Void a Completed Sale

**Endpoint:** `POST /api/v1/transactions/{txn_id}/void`

- Implemented functionality to void a completed sales transaction.
- Validated the transaction ID before processing the void request.
- Applied the same-business-day restriction for voiding transactions.
- Integrated manager authorization to control void operations.
- Ensured that unauthorized or ineligible void requests are rejected.

#### 2.2 Offline Transaction Synchronization

**Endpoint:** `POST /api/v1/sync`

- Implemented functionality to post queued offline transactions.
- Processed offline transaction batches through the synchronization API.
- Applied batch-size validation before processing.
- Enforced the maximum batch size of 500 transactions.
- Handled invalid synchronization requests according to project requirements.

### 3. Validation and Error Handling

Implemented the required validation scenarios based on TDD Section 14.

| Status Code | Scenario |
|---|---|
| 403 Forbidden | User does not have manager authorization to void a transaction. |
| 422 Unprocessable Entity | Transaction is not from the same business day. |
| 400 Bad Request | Offline synchronization batch contains more than 500 transactions. |

### 4. Key Concepts Applied

- SQL aggregate functions and grouping for transaction analysis.
- Database queries for retrieving transaction information.
- Transaction validation and business-day restrictions.
- Manager authorization and access control.
- Offline transaction synchronization.
- Batch processing and request validation.
- API error handling using appropriate HTTP status codes.
- POS transaction management and business rules.

### 5. Expected API Behaviour

The transaction void API validates the requested transaction and checks whether the user has manager authorization. It also ensures that the completed sale belongs to the same business day before allowing it to be voided.

The synchronization API accepts queued offline transactions and validates the batch size before processing. Requests containing more than 500 transactions are rejected with a `400 Bad Request` response.

Invalid requests are handled using the appropriate HTTP status codes defined in TDD Section 14.

### 6. Key Learnings

- Understood how transaction queries support POS operations.
- Learned how to implement completed sale void functionality.
- Applied business-day validation and manager authorization.
- Understood offline transaction synchronization.
- Learned how batch-size limits help control API processing.
- Practised handling API validation errors using appropriate HTTP status codes.
- Connected database concepts with real-world retail transaction workflows.

### 7. Conclusion

Completed the RET-CP-02 project task for SQL Aggregates & Grouping by implementing completed sale void functionality and offline transaction synchronization with the required authorization, business-day, and batch-size validations.

**Task:** W5D1 – S2-T18  
**Project:** RET-CP-02 – POS & In-Store Transaction Management

**Endpoints:**

- `POST /api/v1/transactions/{txn_id}/void`
- `POST /api/v1/sync`