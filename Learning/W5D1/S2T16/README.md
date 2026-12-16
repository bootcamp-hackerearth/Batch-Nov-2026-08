# S2-T16 – SQL Aggregates & Grouping

## 1. What are Aggregate Functions?

Aggregate functions perform calculations on multiple rows and return a single result.

Important aggregate functions:

- COUNT() – Counts rows.
- SUM() – Calculates the total.
- AVG() – Calculates the average.
- MAX() – Finds the highest value.
- MIN() – Finds the lowest value.

## 2. What is GROUP BY?

GROUP BY is used to group rows that have the same value in a particular column.

Example:

```sql
SELECT status, COUNT(*)
FROM txn
GROUP BY status;
```

This query counts how many transactions belong to each status.

## 3. What is HAVING?

HAVING is used to filter grouped results based on aggregate conditions.

Example:

```sql
SELECT status, COUNT(*)
FROM txn
GROUP BY status
HAVING COUNT(*) > 2;
```

This displays only statuses having more than two transactions.

## 4. Difference between WHERE and HAVING

- WHERE filters individual rows before grouping.
- HAVING filters groups after grouping.

## 5. Application in RET-CP-02

SQL Aggregates & Grouping can be used in the POS project to:

- Count completed and returned transactions.
- Calculate total sales.
- Find average transaction amounts.
- Find the highest and lowest sales.
- Group transactions by status.
- Prepare sales and reconciliation reports.

## 6. What I Understood

Aggregate functions help summarize transaction data. GROUP BY organizes transactions into groups, and HAVING filters those groups. These concepts help generate useful POS reports without manually checking every transaction.