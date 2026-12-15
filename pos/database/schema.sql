-- pos/database/schema.sql
--   mysql -u pos_user -p pos_db -e "source pos/database/schema.sql"

CREATE TABLE IF NOT EXISTS txn (
    txn_id          CHAR(36)       NOT NULL,                      -- UUID created on the till
    store_id        VARCHAR(20)    NOT NULL,                      -- from store master
    till_id         VARCHAR(20)    NOT NULL,                      -- till number
    cashier_id      VARCHAR(50)    NOT NULL,                      -- logged-in user
    business_date   DATE           NOT NULL,                      -- store business date
    status          VARCHAR(20)    NOT NULL DEFAULT 'open',
    subtotal        DECIMAL(12,2)  NOT NULL DEFAULT 0.00,
    discount_total  DECIMAL(12,2)  NOT NULL DEFAULT 0.00,
    tax_total       DECIMAL(12,2)  NOT NULL DEFAULT 0.00,
    grand_total     DECIMAL(12,2)  NOT NULL DEFAULT 0.00,
    offline         BOOLEAN        NOT NULL DEFAULT FALSE,        -- true if created offline
    synced_at       TIMESTAMP      NULL DEFAULT NULL,             -- null until synced

    PRIMARY KEY (txn_id),

    CONSTRAINT chk_txn_status
        CHECK (status IN ('open', 'completed', 'voided', 'partially_returned', 'returned')),
    CONSTRAINT chk_txn_amounts_not_negative
        CHECK (subtotal >= 0 AND discount_total >= 0 AND tax_total >= 0 AND grand_total >= 0),
    CONSTRAINT chk_txn_grand_total
        CHECK (grand_total = subtotal - discount_total),

    -- the end-of-day reconciliation looks up one till on one business date
    INDEX idx_txn_till_date (store_id, till_id, business_date)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4;