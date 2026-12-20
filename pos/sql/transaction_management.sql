-- Run each section separately and inspect the result before moving on.


USE pos_central;

-- Dedicated test transaction ID used only for this demonstration.
-- If this ID already exists, choose another UUID before running Section 1.
SET @demo_txn_id = 'f2222222-2222-4222-8222-222222222222';

-- ------------------------------------------------------------
-- SECTION 1: START TRANSACTION + COMMIT
-- Goal: Insert a dedicated demonstration transaction and commit it.
-- Expected: The row remains in txn after COMMIT.
-- ------------------------------------------------------------

START TRANSACTION;

INSERT INTO txn (
    txn_id,
    store_id,
    till_id,
    cashier_id,
    business_date,
    status,
    subtotal,
    discount_total,
    tax_total,
    grand_total,
    offline,
    synced_at
)
SELECT
    @demo_txn_id,
    'STORE_DEMO',
    'TILL_DEMO',
    'CASHIER_DEMO',
    CURRENT_DATE(),
    'completed',
    100.00,
    0.00,
    0.00,
    100.00,
    0,
    NULL
WHERE NOT EXISTS (
    SELECT 1
    FROM txn
    WHERE txn_id = @demo_txn_id
);

COMMIT;

-- Verify the committed row.
SELECT txn_id, store_id, till_id, status, grand_total
FROM txn
WHERE txn_id = @demo_txn_id;


-- ------------------------------------------------------------
-- SECTION 2: ROLLBACK
-- Goal: Make a temporary change, then undo it.
-- Expected: discount_total remains unchanged after ROLLBACK.
-- ------------------------------------------------------------

START TRANSACTION;

UPDATE txn
SET discount_total = discount_total + 10.00
WHERE txn_id = @demo_txn_id;

-- Check the temporary value inside the transaction.
SELECT txn_id, discount_total
FROM txn
WHERE txn_id = @demo_txn_id;

ROLLBACK;

-- Verify that the temporary update was undone.
SELECT txn_id, discount_total
FROM txn
WHERE txn_id = @demo_txn_id;


-- ------------------------------------------------------------
-- SECTION 3: SAVEPOINT + ROLLBACK TO SAVEPOINT + COMMIT
-- Goal: Keep the first update, undo the second update, then commit.
-- Expected: discount_total increases by 5.00, not by 12.00.
-- ------------------------------------------------------------

START TRANSACTION;

-- First change: this should be kept.
UPDATE txn
SET discount_total = discount_total + 5.00
WHERE txn_id = @demo_txn_id;

SAVEPOINT before_second_update;

-- Second change: this should be undone.
UPDATE txn
SET discount_total = discount_total + 7.00
WHERE txn_id = @demo_txn_id;

-- See both changes before rolling back to the savepoint.
SELECT txn_id, discount_total
FROM txn
WHERE txn_id = @demo_txn_id;

ROLLBACK TO SAVEPOINT before_second_update;

-- Only the first +5.00 update should remain.
SELECT txn_id, discount_total
FROM txn
WHERE txn_id = @demo_txn_id;

COMMIT;

-- Verify the final committed value.
SELECT txn_id, discount_total
FROM txn
WHERE txn_id = @demo_txn_id;


-- ------------------------------------------------------------
-- SECTION 4: CLEANUP (OPTIONAL)
-- Run this section only when you no longer need the demo row.
-- It deletes only the dedicated demonstration transaction.
-- ------------------------------------------------------------

-- START TRANSACTION;
-- DELETE FROM txn
-- WHERE txn_id = @demo_txn_id
--   AND store_id = 'STORE_DEMO'
--   AND till_id = 'TILL_DEMO'
--   AND cashier_id = 'CASHIER_DEMO';
-- COMMIT;

-- Note:
-- Do not run the cleanup while any child records reference this
-- transaction. This demonstration script does not create child rows.
