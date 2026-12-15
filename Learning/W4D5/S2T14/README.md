# S2-T14 – SQL DML, Queries & Transactions

## Objective
To practice SQL DML operations, SELECT queries, and transaction handling using MySQL.

## Database
- Database name: `library_db`
- Tables: `books`, `members`, `loans`

## 1. Seed Data
Inserted sample records into all three tables.

| Table | Records |
|---|---:|
| books | 3 |
| members | 3 |
| loans | 2 |

## 2. SELECT Queries
Created `queries.sql` containing 10 SELECT queries.

Topics covered:
- SELECT all records
- WHERE condition
- ORDER BY
- LIKE operator
- COUNT function
- INNER JOIN
- IS NULL condition

All 10 queries executed successfully.

## 3. Transaction and Rollback
- Started a transaction using `START TRANSACTION`.
- Inserted a temporary loan record.
- Forced a foreign key error using an invalid member ID.
- Executed `ROLLBACK`.
- Verified that the loans table still contained only the original 2 records.

## 4. Files
- `queries.sql` – Contains 10 SELECT queries.
- `README.md` – Task explanation and execution summary.

## 5. Result
Successfully completed the SQL DML, query execution, transaction, and rollback exercises using MySQL.
