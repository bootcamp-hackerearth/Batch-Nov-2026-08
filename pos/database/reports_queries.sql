-- Report queries for reconciliation. Tables: txn, txn_line, tender, return_line.

-- Q1. Per-sale payment check using a CTE and LEFT JOINs.
--     Tenders and refunds are summed per sale first, so a sale total is never repeated per row.
--     COALESCE turns "no tender / no refund" (NULL) into 0.
WITH paid AS (
    SELECT txn_id, SUM(amount) AS tendered FROM tender GROUP BY txn_id
), refunded AS (
    SELECT original_txn_id AS txn_id, SUM(refund_amount) AS refunded
    FROM return_line WHERE original_txn_id IS NOT NULL GROUP BY original_txn_id
)
SELECT t.txn_id, t.grand_total,
       COALESCE(p.tendered, 0) AS tendered,
       COALESCE(r.refunded, 0) AS refunded
FROM txn t
LEFT JOIN paid p     ON p.txn_id = t.txn_id
LEFT JOIN refunded r ON r.txn_id = t.txn_id
WHERE t.store_id = 'S001' AND t.till_id = 'T01' AND t.business_date = '2026-12-02'
  AND t.status IN ('completed', 'partially_returned', 'returned');

-- Q2. Correlated subquery: sales where the money taken is below the total (exceptions).
--     The inner query refers to t.txn_id from the outer query, so it runs once per sale.
SELECT t.txn_id, t.grand_total,
       (SELECT COALESCE(SUM(td.amount), 0) FROM tender td WHERE td.txn_id = t.txn_id) AS tendered
FROM txn t
WHERE t.grand_total > (SELECT COALESCE(SUM(td.amount), 0) FROM tender td WHERE td.txn_id = t.txn_id);

-- Q3. GROUP BY + HAVING: tills with more than 5 sales on a day, with their totals.
SELECT till_id, business_date, COUNT(*) AS sales, SUM(grand_total) AS total
FROM txn
WHERE status <> 'voided'
GROUP BY till_id, business_date
HAVING COUNT(*) > 5;