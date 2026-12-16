# S2-T22 – Subqueries & Correlated Subqueries

## 1. What is a subquery?
A subquery is a SQL query inside another SQL query. The inner query provides a result that the outer query uses.

**Why is it used?**
- To perform calculations before filtering records.
- To compare values with averages, maximums, or minimums.
- To filter data based on another query's result.

## 2. What is a correlated subquery?
A correlated subquery depends on the outer query. It uses a column from the outer query to perform its own filtering.

**Why is it used?**
- To compare each record with related records.
- To find values above or below a group average.
- To check whether related records exist.

## 3. Important keywords
- IN – checks whether a value matches any value returned by a subquery.
- EXISTS – checks whether a subquery returns at least one row.
- NOT EXISTS – checks whether no matching row exists.
- ANY – compares a value with at least one returned value.
- ALL – compares a value with every returned value.

## 4. RET-CP-02 application

Example 1: Find transactions above the overall average transaction amount.

```sql
SELECT txn_id, grand_total
FROM txn
WHERE grand_total > (
    SELECT AVG(grand_total)
    FROM txn
);
```

Example 2: Find transactions above their own store's average transaction amount.

```sql
SELECT t1.txn_id, t1.store_id, t1.grand_total
FROM txn t1
WHERE t1.grand_total > (
    SELECT AVG(t2.grand_total)
    FROM txn t2
    WHERE t2.store_id = t1.store_id
);
```

## 5. Difference
A normal subquery works independently of the outer query. A correlated subquery refers to the outer query and depends on its current row.

## 6. Key takeaway
Subqueries help us use the result of one query inside another. Correlated subqueries help us compare each record with related records.

**S2-T22 status:** Foundation notes prepared. Hands-on SQL practice is the next step.