-- # POS Sprint 2 – CRUD Operation Verification
-- # Database: pos_central

USE pos_central;

-- 1. Display all transactions
SELECT *
FROM txn
ORDER BY business_date DESC;

-- 2. Display transaction details with product lines
SELECT
    t.txn_id,
    t.status,
    t.store_id,
    t.till_id,
    t.business_date,
    t.grand_total,
    tl.line_no,
    tl.sku_id,
    tl.qty,
    tl.unit_price,
    tl.line_total
FROM txn t
LEFT JOIN txn_line tl
    ON t.txn_id = tl.txn_id
ORDER BY t.business_date DESC, t.txn_id;

-- 3. Display transaction payment details
SELECT
    t.txn_id,
    t.status,
    td.method,
    td.amount,
    td.reference
FROM txn t
LEFT JOIN tender td
    ON t.txn_id = td.txn_id
ORDER BY t.business_date DESC;

-- 4. Verify a particular transaction using its ID
-- Replace the ID below with your Postman transaction ID.

SET @transaction_id = 'PASTE_TRANSACTION_ID_HERE';

SELECT *
FROM txn
WHERE txn_id = @transaction_id;

-- 5. Verify transaction line records
SELECT *
FROM txn_line
WHERE txn_id = @transaction_id;

-- 6. Verify tender records
SELECT *
FROM tender
WHERE txn_id = @transaction_id;

-- 7. Verify transaction status and total
SELECT
    txn_id,
    status,
    subtotal,
    discount_total,
    tax_total,
    grand_total
FROM txn
WHERE txn_id = @transaction_id;