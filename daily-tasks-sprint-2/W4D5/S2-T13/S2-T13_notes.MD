# W4D5 – S2-T13: SQL DML, Queries & Transactions
## Foundation / Learning Task

### 1. Objective

To understand the basic concepts of SQL DML, queries, and transactions, and learn how to insert, retrieve, update, delete, and manage data in a database.

### 2. Introduction to SQL DML

DML stands for **Data Manipulation Language**. It is used to manage the data stored inside database tables.

The main DML commands are:

| Command | Description |
|---|---|
| INSERT | Adds new records into a table. |
| SELECT | Retrieves records from a table. |
| UPDATE | Modifies existing records. |
| DELETE | Removes records from a table. |

### 3. INSERT Statement

The `INSERT` command is used to add new records into a table.

```sql
INSERT INTO products (product_name, price)
VALUES ('Keyboard', 750.00);
```

**Purpose:** Adds a new product record to the products table.

### 4. SELECT Statement

The `SELECT` command retrieves data from database tables.

```sql
-- Retrieve all records
SELECT * FROM products;

-- Retrieve selected columns
SELECT product_name, price
FROM products;

-- Retrieve records using WHERE
SELECT * FROM products
WHERE price > 500;
```

**Important concepts:**

- `WHERE` – Filters records based on a condition.
- `ORDER BY` – Sorts records in ascending or descending order.
- `LIMIT` – Restricts the number of returned records.
- `DISTINCT` – Removes duplicate values from the result.

### 5. UPDATE Statement

The `UPDATE` command modifies existing records.

```sql
UPDATE products
SET price = 850.00
WHERE product_name = 'Keyboard';
```

**Purpose:** Updates the price of an existing product.

The `WHERE` condition is important because without it, all records in the table may be updated.

### 6. DELETE Statement

The `DELETE` command removes records from a table.

```sql
DELETE FROM products
WHERE product_name = 'Keyboard';
```

**Purpose:** Deletes the specified product record.

Using `DELETE` without a `WHERE` condition removes all records from the table.

### 7. SQL Querying Concepts

SQL provides different clauses and functions to retrieve and analyse data.

| Concept | Purpose |
|---|---|
| WHERE | Filters records. |
| ORDER BY | Sorts query results. |
| LIMIT | Limits the number of records. |
| GROUP BY | Groups records with common values. |
| HAVING | Filters grouped results. |
| JOIN | Combines records from multiple tables. |
| COUNT() | Counts records. |
| SUM() | Calculates the total. |
| AVG() | Calculates the average. |
| MIN() | Finds the minimum value. |
| MAX() | Finds the maximum value. |

**Example – GROUP BY:**

```sql
SELECT category_id, COUNT(*) AS total_products
FROM products
GROUP BY category_id;
```

**Example – JOIN:**

```sql
SELECT products.product_name, categories.category_name
FROM products
INNER JOIN categories
ON products.category_id = categories.category_id;
```

### 8. SQL Transactions

A transaction is a group of SQL operations treated as a single unit of work.

Transactions help maintain data consistency. Either all required operations succeed, or changes can be rolled back.

#### ACID Properties

| Property | Description |
|---|---|
| Atomicity | All operations succeed together or none take effect. |
| Consistency | Data remains valid before and after a transaction. |
| Isolation | Concurrent transactions do not interfere improperly. |
| Durability | Committed changes remain saved. |

#### Important Transaction Commands

| Command | Description |
|---|---|
| START TRANSACTION | Begins a transaction. |
| COMMIT | Permanently saves changes. |
| ROLLBACK | Cancels uncommitted changes. |
| SAVEPOINT | Creates a point to which a transaction can roll back. |
| ROLLBACK TO SAVEPOINT | Reverts changes to a specified savepoint. |

**Example:**

```sql
START TRANSACTION;

UPDATE accounts
SET balance = balance - 500
WHERE account_id = 1;

UPDATE accounts
SET balance = balance + 500
WHERE account_id = 2;

COMMIT;
```

If an error occurs before committing, `ROLLBACK` can be used to cancel the uncommitted changes.

### 9. Practical Example in RET-CP-02 POS Application

SQL DML and transactions are important in a Point-of-Sale application.

Examples:

- `INSERT` – Add a new sales transaction.
- `SELECT` – Retrieve transaction and product details.
- `UPDATE` – Update product or inventory information.
- `DELETE` – Remove permitted records.
- `JOIN` – Retrieve transaction details along with product information.
- `GROUP BY` – Calculate sales totals by product or category.
- `COMMIT` – Save a completed sale.
- `ROLLBACK` – Cancel incomplete transaction changes.

### 10. Difference Between DDL, DML and TCL

| Language | Full Form | Purpose |
|---|---|---|
| DDL | Data Definition Language | Creates and modifies database structures. |
| DML | Data Manipulation Language | Inserts, retrieves, updates, and deletes data. |
| TCL | Transaction Control Language | Manages database transactions. |

### 11. Key Learnings

- Understood the purpose of SQL DML commands.
- Learned how to insert, retrieve, update, and delete records.
- Understood filtering, sorting, grouping, and joining data.
- Learned aggregate functions for analysing database records.
- Understood transactions and ACID properties.
- Learned how COMMIT, ROLLBACK, and SAVEPOINT maintain data consistency.
- Identified how SQL operations are used in real-world POS applications.

### 12. Conclusion

SQL DML, Queries, and Transactions are essential for managing and retrieving database information. These concepts help developers perform database operations safely, maintain data integrity, and handle real-world business transactions efficiently.

**Task:** W4D5 – S2-T13  
**Topic:** SQL DML, Queries & Transactions  
**Task Type:** Foundation / Learning Task