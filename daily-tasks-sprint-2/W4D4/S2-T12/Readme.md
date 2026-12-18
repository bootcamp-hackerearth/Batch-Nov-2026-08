# W4D4 – S2-T12: RET-CP-02 Project Task
## SQL DDL – Databases, Tables & Constraints

### 1. Objective
Implemented the SQL DDL-related project work in the RET-CP-02 (POS & In-Store Transaction Management) application to support completed sales and transaction data management.

### 2. Project Implementation
Worked on the transaction creation functionality:

- Implemented `POST /api/v1/transactions` to create a completed sale.
- Used `txn_id` to support idempotent transaction creation.
- Ensured that repeated requests with the same transaction ID do not create duplicate transactions.
- Applied request-body validation before processing transactions.
- Integrated transaction validation with the POS business rules.

### 3. Validation and Error Handling

Implemented the required validation scenarios based on TDD Section 14:

| Status Code | Scenario |
|---|---|
| 400 Bad Request | Invalid or malformed request body. |
| 422 Unprocessable Entity | Tender amount sum does not match `grand_total`. |
| 403 Forbidden | Discount requires approval. |

### 4. Key Concepts Applied

- SQL database and table design.
- Primary keys and foreign keys.
- Data integrity and validation.
- Idempotency in transaction processing.
- HTTP status codes and API error handling.
- POS transaction business rules.

### 5. Expected API Behaviour

The transaction endpoint validates incoming sale details before creating a completed sale. It prevents duplicate transaction creation using `txn_id` and rejects requests that violate the required validation and approval rules.

### 6. Key Learnings

- Understood how database design supports real-world POS applications.
- Applied validation rules to transaction creation.
- Learned the importance of idempotency in preventing duplicate sales.
- Practised handling API errors using appropriate HTTP status codes.
- Connected database concepts with practical retail transaction workflows.

### 7. Conclusion

Completed the RET-CP-02 project task for SQL DDL and database-related transaction management by implementing the transaction creation workflow and applying the required validation, idempotency, and approval rules.

**Task:** W4D4 – S2-T12  
**Project:** RET-CP-02 – POS & In-Store Transaction Management  
**Endpoint:** `POST /api/v1/transactions`