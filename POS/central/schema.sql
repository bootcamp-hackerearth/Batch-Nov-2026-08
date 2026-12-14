
CREATE DATABASE IF NOT EXISTS retail_pos_db;

USE retail_pos_db;

CREATE TABLE txn (
    txn_id CHAR(36) PRIMARY KEY,
    store_id VARCHAR(50) NOT NULL,
    till_id VARCHAR(50) NOT NULL,
    cashier_id VARCHAR(50) NOT NULL,
    business_date DATE NOT NULL,

    status VARCHAR(30) NOT NULL,

    subtotal DECIMAL(12,2) NOT NULL,
    discount_total DECIMAL(12,2) NOT NULL,
    tax_total DECIMAL(12,2) NOT NULL,
    grand_total DECIMAL(12,2) NOT NULL,

    offline BOOLEAN NOT NULL,
    synced_at TIMESTAMP NULL,

    CONSTRAINT chk_txn_status
    CHECK (status IN (
        'open',
        'completed',
        'voided',
        'partially_returned',
        'returned'
    )),

    CONSTRAINT chk_txn_amounts
    CHECK (
        subtotal >= 0
        AND discount_total >= 0
        AND tax_total >= 0
        AND grand_total >= 0
    )
);
