
CREATE DATABASE IF NOT EXISTS retail_pos_db;

USE retail_pos_db;

-- 1.txn Table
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

-- 2. Transaction Line Table
CREATE TABLE txn_line (
    txn_id CHAR(36) NOT NULL,
    line_no INT NOT NULL,
    sku_id VARCHAR(50) NOT NULL,
    qty INT NOT NULL,
    unit_price DECIMAL(10,2) NOT NULL,
    line_discount_pct DECIMAL(5,2) NOT NULL DEFAULT 0,
    tax_rate INT NOT NULL,
    line_total DECIMAL(12,2) NOT NULL,

    PRIMARY KEY (txn_id, line_no),

    CONSTRAINT fk_txn_line_txn
        FOREIGN KEY (txn_id)
        REFERENCES txn(txn_id),

    CONSTRAINT chk_txn_line_no
        CHECK (line_no >= 1),

    CONSTRAINT chk_txn_line_qty
        CHECK (qty >= 1),

    CONSTRAINT chk_txn_line_discount
        CHECK (line_discount_pct BETWEEN 0 AND 100),

    CONSTRAINT chk_txn_line_tax
        CHECK (tax_rate IN (5, 12, 18, 28)),

    CONSTRAINT chk_txn_line_amounts
        CHECK (unit_price >= 0 AND line_total >= 0)
);

-- 3. Tender Table
CREATE TABLE tender (
    txn_id CHAR(36) NOT NULL,
    seq INT NOT NULL,
    method VARCHAR(20) NOT NULL,
    amount DECIMAL(12,2) NOT NULL,
    reference VARCHAR(255) NULL,

    PRIMARY KEY (txn_id, seq),

    CONSTRAINT fk_tender_txn
        FOREIGN KEY (txn_id)
        REFERENCES txn(txn_id),

    CONSTRAINT chk_tender_seq
        CHECK (seq >= 1),

    CONSTRAINT chk_tender_method
        CHECK (method IN ('cash', 'card', 'upi', 'gift_card')),

    CONSTRAINT chk_tender_amount
        CHECK (amount > 0)
);



-- 4. Approval Log Table

CREATE TABLE approval_log (
    id CHAR(36) PRIMARY KEY,
    txn_id CHAR(36) NOT NULL,
    action VARCHAR(50) NOT NULL,
    manager_id VARCHAR(50) NOT NULL,
    reason_code VARCHAR(100) NOT NULL,
    created_at TIMESTAMP NOT NULL,

    CONSTRAINT fk_approval_log_txn
        FOREIGN KEY (txn_id)
        REFERENCES txn(txn_id),

    CONSTRAINT chk_approval_log_action
        CHECK (action IN (
            'discount_override',
            'return_no_receipt',
            'void'
        ))
);


-- 5. Return Line Table

CREATE TABLE return_line (
    return_id CHAR(36) PRIMARY KEY,
    original_txn_id CHAR(36) NOT NULL,
    line_no INT NOT NULL,
    qty_returned INT NOT NULL,
    refund_amount DECIMAL(12,2) NOT NULL,
    created_at TIMESTAMP NOT NULL,

    CONSTRAINT fk_return_line_txn
        FOREIGN KEY (original_txn_id)
        REFERENCES txn(txn_id),

    CONSTRAINT chk_return_line_qty
        CHECK (qty_returned >= 1)
);
