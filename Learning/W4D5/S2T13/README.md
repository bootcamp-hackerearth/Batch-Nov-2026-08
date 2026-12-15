# W4D5 – SQL DML, Queries & Transactions

## Objective
Understand SQL DML commands, queries and database transactions and their use in the RET-CP-02 POS project.

## 1. SQL DML
DML means Data Manipulation Language. It is used to add, view, modify and delete database records.

- INSERT – Add records.
- SELECT – Retrieve records.
- UPDATE – Modify records.
- DELETE – Delete records.

## 2. SQL Queries
Queries are used to retrieve specific information from database tables.

Important keywords:
- WHERE – Filter records.
- ORDER BY – Sort records.
- GROUP BY – Group records.
- HAVING – Filter grouped results.
- JOIN – Combine related tables.
- LIMIT – Restrict the result count.

## 3. SQL Transactions
A transaction is a group of database operations treated as one unit.

- BEGIN – Start a transaction.
- COMMIT – Save changes.
- ROLLBACK – Undo uncommitted changes.
- SAVEPOINT – Create a rollback point.

## 4. ACID Properties
- Atomicity – All operations succeed or none do.
- Consistency – Data follows database rules.
- Isolation – Transactions do not interfere incorrectly.
- Durability – Committed data remains saved.

## 5. Application in RET-CP-02
- INSERT can save transaction, sale line and tender records.
- SELECT can retrieve sales and payment details.
- UPDATE can modify permitted transaction information.
- JOIN can combine transaction and tender information.
- GROUP BY can calculate transaction counts and totals.
- COMMIT and ROLLBACK protect transaction consistency.

## 6. Practical Example
When a customer completes a POS sale, the transaction header, sale lines and tenders must be saved together. If saving fails, the database transaction should be rolled back.

## Conclusion
SQL DML helps manage database records, queries help retrieve useful information, and transactions ensure that related database operations are handled safely.
