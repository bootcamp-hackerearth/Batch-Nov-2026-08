# S2-T19 – SQL JOINs

## 1. What is a JOIN?

A JOIN is an SQL operation used to combine data from multiple tables using a related column.

## 2. Why do we use JOINs?

- To retrieve related information from different tables.
- To avoid storing the same information repeatedly.
- To generate useful reports.
- To understand relationships between database tables.

## 3. Types of JOINs

1. **INNER JOIN:** Returns only matching records from both tables.
2. **LEFT JOIN:** Returns all records from the left table and matching records from the right table.
3. **RIGHT JOIN:** Returns all records from the right table and matching records from the left table.
4. **FULL OUTER JOIN:** Returns matching and non-matching records from both tables.

## 4. Important SQL keywords

- `SELECT` – selects columns.
- `FROM` – specifies the first table.
- `JOIN` – combines tables.
- `ON` – specifies the matching condition.
- `WHERE` – filters the result.
- `AS` – gives a temporary alias to a table or column.

## 5. Application in RET-CP-02 POS

The POS project contains related transaction data:

- `Txn` – transaction information.
- `TxnLine` – products belonging to a transaction.
- `Tender` – payment information.

The transaction ID (`txn_id`) connects these records.

JOINs can help generate transaction reports containing transaction details, purchased products, quantities and payment information.

## 6. Practical example

Display transaction IDs and their product details:

```sql
SELECT t.txn_id, tl.sku_id, tl.qty
FROM transactions t
INNER JOIN transaction_lines tl
ON t.txn_id = tl.txn_id;
```

*Note: Table names in this example are illustrative. Verify the actual database table names before execution.*

## 7. What I learned

- JOINs combine related data from multiple tables.
- INNER JOIN retrieves matching records.
- LEFT JOIN preserves all records from the left table.
- The ON condition defines how tables are connected.
- In POS, JOINs are useful for transaction and sales reports.

## 8. Questions to clarify

1. What is the difference between INNER JOIN and LEFT JOIN?
2. When should we use multiple JOINs?
3. How are SQL JOINs implemented using SQLAlchemy `select()`?
