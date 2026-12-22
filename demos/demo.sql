INSERT INTO txn (txn_id, store_id, till_id, cashier_id, business_date, status, subtotal, discount_total, tax_total, grand_total)
VALUES ('d1111111-1111-1111-1111-111111111111', 'S001', 'T01', 'C01', CURDATE(), 'completed', 2360.00, 236.00, 324.00, 2124.00);
INSERT INTO txn_line (txn_id, line_no, sku_id, qty, unit_price, line_discount_pct, tax_rate, line_total)
VALUES ('d1111111-1111-1111-1111-111111111111', 1, 'SKU001', 2, 1180.00, 10, 18, 2124.00);

-- 2a. the same primary key (txn_id, line_no) again
INSERT INTO txn_line (txn_id, line_no, sku_id, qty, unit_price, line_discount_pct, tax_rate, line_total)
VALUES ('d1111111-1111-1111-1111-111111111111', 1, 'SKU002', 1, 99.00, 0, 12, 99.00);
-- 2b. a line for a sale that does not exist (foreign key)
INSERT INTO txn_line (txn_id, line_no, sku_id, qty, unit_price, line_discount_pct, tax_rate, line_total)
VALUES ('99999999-9999-9999-9999-999999999999', 1, 'SKU002', 1, 99.00, 0, 12, 99.00);
-- 2c. quantity 0 (CHECK)
INSERT INTO txn_line (txn_id, line_no, sku_id, qty, unit_price, line_discount_pct, tax_rate, line_total)
VALUES ('d1111111-1111-1111-1111-111111111111', 2, 'SKU002', 0, 99.00, 0, 12, 0.00);
-- 2d. a tax rate that does not exist (CHECK)
INSERT INTO txn_line (txn_id, line_no, sku_id, qty, unit_price, line_discount_pct, tax_rate, line_total)
VALUES ('d1111111-1111-1111-1111-111111111111', 2, 'SKU002', 1, 99.00, 0, 7, 99.00);
-- 2e. delete a sale that has lines (ON DELETE RESTRICT)
DELETE FROM txn WHERE txn_id = 'd1111111-1111-1111-1111-111111111111';

-- 3. clean up (lines first, then the sale)
DELETE FROM txn_line WHERE txn_id = 'd1111111-1111-1111-1111-111111111111';
DELETE FROM txn WHERE txn_id = 'd1111111-1111-1111-1111-111111111111';

-- Transaction demo: a sale is saved as a whole, or not at all.
-- A. ROLLBACK: the tender is short, so nothing is kept.
START TRANSACTION;
INSERT INTO txn (txn_id, store_id, till_id, cashier_id, business_date, status,
                 subtotal, discount_total, tax_total, grand_total)
VALUES ('e1111111-1111-1111-1111-111111111111', 'S001', 'T01', 'C01', '2026-12-02', 'completed',
        2360.00, 236.00, 324.00, 2124.00);
INSERT INTO txn_line (txn_id, line_no, sku_id, qty, unit_price, line_discount_pct, tax_rate, line_total)
VALUES ('e1111111-1111-1111-1111-111111111111', 1, 'SKU001', 2, 1180.00, 10, 18, 2124.00);
SELECT COUNT(*) AS rows_inside_transaction FROM txn WHERE txn_id = 'e1111111-1111-1111-1111-111111111111';  -- 1
ROLLBACK;
SELECT COUNT(*) AS rows_after_rollback FROM txn WHERE txn_id = 'e1111111-1111-1111-1111-111111111111';      -- 0

-- B. SAVEPOINT: the second sale of a batch fails, the first one is kept.
START TRANSACTION;
INSERT INTO txn (txn_id, store_id, till_id, cashier_id, business_date, status,
                 subtotal, discount_total, tax_total, grand_total)
VALUES ('e2222222-2222-2222-2222-222222222222', 'S001', 'T01', 'C01', '2026-12-02', 'completed',
        100.00, 0.00, 0.00, 100.00);
SAVEPOINT before_sale_2;
INSERT INTO txn (txn_id, store_id, till_id, cashier_id, business_date, status,
                 subtotal, discount_total, tax_total, grand_total)
VALUES ('e3333333-3333-3333-3333-333333333333', 'S001', 'T01', 'C01', '2026-12-02', 'completed',
        100.00, 0.00, 0.00, 999.00);          -- fails chk_txn_grand_total
ROLLBACK TO SAVEPOINT before_sale_2;
COMMIT;
SELECT txn_id FROM txn WHERE txn_id IN ('e2222222-2222-2222-2222-222222222222',
                                        'e3333333-3333-3333-3333-333333333333');   -- only e222...
DELETE FROM txn WHERE txn_id = 'e2222222-2222-2222-2222-222222222222';