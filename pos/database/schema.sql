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

CREATE TABLE IF NOT EXISTS txn_line (
    txn_id             CHAR(36)       NOT NULL,                   -- the sale this line belongs to
    line_no            INT            NOT NULL,                   -- starts at 1
    sku_id             VARCHAR(30)    NOT NULL,
    qty                INT            NOT NULL,                   -- 1 or more
    unit_price         DECIMAL(10,2)  NOT NULL,                   -- GST-inclusive, INR
    line_discount_pct  DECIMAL(5,2)   NOT NULL DEFAULT 0.00,      -- 0 to 100
    tax_rate           INT            NOT NULL,                   -- 5, 12, 18 or 28
    line_total         DECIMAL(12,2)  NOT NULL,                   -- gross after discount

    PRIMARY KEY (txn_id, line_no),

    CONSTRAINT fk_txn_line_txn
        FOREIGN KEY (txn_id) REFERENCES txn (txn_id) ON DELETE RESTRICT,

    CONSTRAINT chk_txn_line_line_no   CHECK (line_no >= 1),
    CONSTRAINT chk_txn_line_qty       CHECK (qty >= 1),
    CONSTRAINT chk_txn_line_price     CHECK (unit_price >= 0),
    CONSTRAINT chk_txn_line_discount  CHECK (line_discount_pct BETWEEN 0 AND 100),
    CONSTRAINT chk_txn_line_tax_rate  CHECK (tax_rate IN (5, 12, 18, 28)),
    CONSTRAINT chk_txn_line_total     CHECK (line_total >= 0 AND line_total <= qty * unit_price)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4;


CREATE TABLE IF NOT EXISTS tender (
    txn_id     CHAR(36)       NOT NULL,                           -- the sale this payment belongs to
    seq        INT            NOT NULL,                           -- 1, 2, 3 ... within the sale
    method     VARCHAR(20)    NOT NULL,                           -- cash, card, upi, gift_card
    amount     DECIMAL(12,2)  NOT NULL,
    reference  VARCHAR(100)   NULL,                               -- gateway token or gift card last 4 digits

    PRIMARY KEY (txn_id, seq),

    CONSTRAINT fk_tender_txn
        FOREIGN KEY (txn_id) REFERENCES txn (txn_id) ON DELETE RESTRICT,

    CONSTRAINT chk_tender_seq     CHECK (seq >= 1),
    CONSTRAINT chk_tender_method  CHECK (method IN ('cash', 'card', 'upi', 'gift_card')),
    CONSTRAINT chk_tender_amount  CHECK (amount > 0),
    -- everything except cash needs a reference
    CONSTRAINT chk_tender_reference_needed
        CHECK (method = 'cash' OR reference IS NOT NULL),
    -- R-07: a full card number (13 to 16 digits, spaces or dashes allowed) is never stored
    CONSTRAINT chk_tender_no_card_number
        CHECK (reference IS NULL OR reference NOT REGEXP '^([0-9][ -]?){13,16}$')
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4;

CREATE TABLE IF NOT EXISTS approval_log (
    id           CHAR(36)     NOT NULL,                           -- UUID
    txn_id       CHAR(36)     NULL,                               -- the sale; empty only for a no-receipt return
    action       VARCHAR(30)  NOT NULL,                           -- discount_override, return_no_receipt, void
    manager_id   VARCHAR(50)  NOT NULL,                           -- who approved
    reason_code  VARCHAR(30)  NULL,
    created_at   TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (id),

    CONSTRAINT fk_approval_log_txn
        FOREIGN KEY (txn_id) REFERENCES txn (txn_id) ON DELETE RESTRICT,

    CONSTRAINT chk_approval_action
        CHECK (action IN ('discount_override', 'return_no_receipt', 'void')),
    -- discounts and voids belong to a sale; only a no-receipt return has none
    CONSTRAINT chk_approval_txn_needed
        CHECK (action = 'return_no_receipt' OR txn_id IS NOT NULL),
    -- F-02: a discount override needs one of the four reason codes
    CONSTRAINT chk_approval_reason_code
        CHECK (action <> 'discount_override'
               OR (reason_code IS NOT NULL
                   AND reason_code IN ('price_match', 'damaged', 'loyalty_goodwill', 'other'))),

    -- the manager's override report looks up one kind of action over a period
    INDEX idx_approval_action_date (action, created_at)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4;


CREATE TABLE IF NOT EXISTS return_line (
    return_id        CHAR(36)       NOT NULL,                     -- UUID of the return
    line_no          INT            NOT NULL,                     -- line of the original sale
    original_txn_id  CHAR(36)       NULL,                         -- the sale; empty for a no-receipt return
    mobile           VARCHAR(15)    NULL,                         -- the customer of a no-receipt return
    qty_returned     INT            NOT NULL,                     -- 1 or more
    refund_amount    DECIMAL(12,2)  NOT NULL,
    created_at       TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (return_id, line_no),

    -- a return can only point at a line that exists on the original sale
    CONSTRAINT fk_return_line_original_line
        FOREIGN KEY (original_txn_id, line_no) REFERENCES txn_line (txn_id, line_no)
        ON DELETE RESTRICT,

    CONSTRAINT chk_return_line_line_no  CHECK (line_no >= 1),
    CONSTRAINT chk_return_line_qty      CHECK (qty_returned >= 1),
    CONSTRAINT chk_return_line_refund   CHECK (refund_amount >= 0),
    -- a return names either its sale (receipt) or its customer (no receipt)
    CONSTRAINT chk_return_line_origin   CHECK (original_txn_id IS NOT NULL OR mobile IS NOT NULL),

    -- the daily no-receipt limit adds up one customer's returns for one day
    INDEX idx_return_line_mobile_date (mobile, created_at)
) ENGINE = InnoDB DEFAULT CHARSET = utf8mb4;