USE pos_central;


-- 1. AGGREGATE FUNCTIONS: COUNT(), SUM(), AVG()
-- Purpose: Calculate transaction count, total sales and average sale.

SELECT
    COUNT(*) AS total_transactions,
    SUM(grand_total) AS total_sales,
    AVG(grand_total) AS average_transaction_value
FROM txn
WHERE status IN ('completed', 'partially_returned', 'returned');


-- 2. GROUP BY
-- Purpose: Calculate transaction count and sales for each store.

SELECT
    store_id,
    COUNT(*) AS transaction_count,
    SUM(grand_total) AS store_sales
FROM txn
WHERE status IN ('completed', 'partially_returned', 'returned')
GROUP BY store_id;


-- 3. HAVING
-- Purpose: Find stores with sales greater than 1000.

SELECT
    store_id,
    SUM(grand_total) AS store_sales
FROM txn
WHERE status IN ('completed', 'partially_returned', 'returned')
GROUP BY store_id
HAVING SUM(grand_total) > 1000;


-- 4. INNER JOIN
-- Purpose: Display transactions with their purchased items.

SELECT
    t.txn_id,
    t.store_id,
    t.business_date,
    t.status,
    tl.line_no,
    tl.sku_id,
    tl.qty,
    tl.unit_price,
    tl.line_total
FROM txn AS t
INNER JOIN txn_line AS tl
    ON t.txn_id = tl.txn_id
ORDER BY t.business_date DESC;


-- 5. LEFT JOIN
-- Purpose: Display all transactions, including those
-- that do not have matching payment records.

SELECT
    t.txn_id,
    t.store_id,
    t.status,
    t.grand_total,
    te.method AS payment_method,
    te.amount AS payment_amount
FROM txn AS t
LEFT JOIN tender AS te
    ON t.txn_id = te.txn_id
ORDER BY t.txn_id;


-- 6. SELF JOIN
-- Purpose: Find different transactions made by the
-- same cashier at the same store.

SELECT
    t1.store_id,
    t1.cashier_id,
    t1.txn_id AS first_transaction,
    t2.txn_id AS second_transaction
FROM txn AS t1
INNER JOIN txn AS t2
    ON t1.store_id = t2.store_id
    AND t1.cashier_id = t2.cashier_id
    AND t1.txn_id < t2.txn_id;


-- 7. CORRELATED SUBQUERY
-- Purpose: Find transactions whose value is greater
-- than the average transaction value of their store.

SELECT
    t.txn_id,
    t.store_id,
    t.cashier_id,
    t.grand_total
FROM txn AS t
WHERE t.status IN ('completed', 'partially_returned', 'returned')
AND t.grand_total > (
    SELECT AVG(t2.grand_total)
    FROM txn AS t2
    WHERE t2.store_id = t.store_id
    AND t2.status IN ('completed', 'partially_returned', 'returned')
);


-- 8. COMMON TABLE EXPRESSION (CTE)
-- Purpose: Calculate sales summary for each store.

WITH store_sales AS (
    SELECT
        store_id,
        COUNT(*) AS transaction_count,
        SUM(grand_total) AS total_sales,
        AVG(grand_total) AS average_sale
    FROM txn
    WHERE status IN ('completed', 'partially_returned', 'returned')
    GROUP BY store_id
)
SELECT
    store_id,
    transaction_count,
    total_sales,
    average_sale
FROM store_sales
ORDER BY total_sales DESC;


-- 9. MULTI-TABLE JOIN FOR RECONCILIATION
-- Purpose: Compare transaction totals with line and payment summaries.
-- Aggregate child tables separately to avoid duplicate totals.

SELECT
    t.txn_id,
    t.store_id,
    t.status,
    t.grand_total,
    COALESCE(lines.line_count, 0) AS line_count,
    COALESCE(lines.total_quantity, 0) AS total_quantity,
    COALESCE(payments.tender_total, 0.00) AS tender_total
FROM txn AS t
LEFT JOIN (
    SELECT
        txn_id,
        COUNT(*) AS line_count,
        SUM(qty) AS total_quantity
    FROM txn_line
    GROUP BY txn_id
) AS lines
    ON t.txn_id = lines.txn_id
LEFT JOIN (
    SELECT
        txn_id,
        SUM(amount) AS tender_total
    FROM tender
    GROUP BY txn_id
) AS payments
    ON t.txn_id = payments.txn_id
ORDER BY t.business_date DESC;
