
USE pos_central;

-- ------------------------------------------------------------
-- 1. Transaction header
-- ------------------------------------------------------------
CREATE TABLE `txn` (
    `txn_id` VARCHAR(36) NOT NULL,
    `store_id` VARCHAR(50) NOT NULL,
    `till_id` VARCHAR(50) NOT NULL,
    `cashier_id` VARCHAR(50) NOT NULL,
    `business_date` DATE NOT NULL,
    `status` VARCHAR(30) NOT NULL,
    `subtotal` DECIMAL(12,2) NOT NULL,
    `discount_total` DECIMAL(12,2) NOT NULL,
    `tax_total` DECIMAL(12,2) NOT NULL,
    `grand_total` DECIMAL(12,2) NOT NULL,
    `offline` TINYINT(1) NOT NULL,
    `synced_at` DATETIME DEFAULT NULL,
    PRIMARY KEY (`txn_id`),
    CONSTRAINT `ck_txn_status`
        CHECK (`status` IN (
            'open', 'completed', 'cancelled',
            'voided', 'partially_returned', 'returned'
        ))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 2. Transaction line items
-- Composite primary key: (txn_id, line_no)
-- Each line belongs to a transaction.
-- ------------------------------------------------------------
CREATE TABLE `txn_line` (
    `txn_id` VARCHAR(36) NOT NULL,
    `line_no` INT NOT NULL,
    `sku_id` VARCHAR(50) NOT NULL,
    `qty` INT NOT NULL,
    `unit_price` DECIMAL(10,2) NOT NULL,
    `line_discount_pct` DECIMAL(5,2) NOT NULL,
    `tax_rate` INT NOT NULL,
    `line_total` DECIMAL(12,2) NOT NULL,
    PRIMARY KEY (`txn_id`, `line_no`),
    CONSTRAINT `txn_line_ibfk_1`
        FOREIGN KEY (`txn_id`) REFERENCES `txn` (`txn_id`),
    CONSTRAINT `ck_txn_line_discount`
        CHECK (`line_discount_pct` >= 0 AND `line_discount_pct` <= 100),
    CONSTRAINT `ck_txn_line_qty`
        CHECK (`qty` >= 1),
    CONSTRAINT `ck_txn_line_tax_rate`
        CHECK (`tax_rate` IN (5, 12, 18, 28))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 3. Tender / payment records
-- Composite primary key: (txn_id, seq)
-- ------------------------------------------------------------
CREATE TABLE `tender` (
    `txn_id` VARCHAR(36) NOT NULL,
    `seq` INT NOT NULL,
    `method` VARCHAR(20) NOT NULL,
    `amount` DECIMAL(12,2) NOT NULL,
    `reference` VARCHAR(255) DEFAULT NULL,
    PRIMARY KEY (`txn_id`, `seq`),
    CONSTRAINT `tender_ibfk_1`
        FOREIGN KEY (`txn_id`) REFERENCES `txn` (`txn_id`),
    CONSTRAINT `ck_tender_amount`
        CHECK (`amount` > 0),
    CONSTRAINT `ck_tender_method`
        CHECK (`method` IN ('cash', 'card', 'upi', 'gift_card'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 4. Manager approval audit log
-- txn_id is nullable for approvals not tied to a transaction.
-- ------------------------------------------------------------
CREATE TABLE `approval_log` (
    `id` VARCHAR(36) NOT NULL,
    `txn_id` VARCHAR(36) DEFAULT NULL,
    `action` VARCHAR(50) NOT NULL,
    `manager_id` VARCHAR(50) NOT NULL,
    `reason_code` VARCHAR(100) NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `txn_id` (`txn_id`),
    CONSTRAINT `approval_log_ibfk_1`
        FOREIGN KEY (`txn_id`) REFERENCES `txn` (`txn_id`),
    CONSTRAINT `ck_approval_action`
        CHECK (`action` IN (
            'discount_override', 'return_no_receipt', 'void'
        ))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 5. Receipt-based return lines
-- Composite primary key: (return_id, line_no)
-- References the original purchased transaction line.
-- ------------------------------------------------------------
CREATE TABLE `return_line` (
    `return_id` VARCHAR(36) NOT NULL,
    `original_txn_id` VARCHAR(36) NOT NULL,
    `line_no` INT NOT NULL,
    `qty_returned` INT NOT NULL,
    `refund_amount` DECIMAL(12,2) NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`return_id`, `line_no`),
    KEY `fk_return_original_line` (`original_txn_id`, `line_no`),
    CONSTRAINT `fk_return_original_line`
        FOREIGN KEY (`original_txn_id`, `line_no`)
        REFERENCES `txn_line` (`txn_id`, `line_no`),
    CONSTRAINT `ck_return_qty`
        CHECK (`qty_returned` >= 1),
    CONSTRAINT `ck_return_refund`
        CHECK (`refund_amount` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ------------------------------------------------------------
-- 6. No-receipt return records
-- Stored independently because there is no original transaction
-- line to reference.
-- ------------------------------------------------------------
CREATE TABLE `no_receipt_return` (
    `return_id` VARCHAR(36) NOT NULL,
    `line_no` INT NOT NULL,
    `mobile` VARCHAR(10) NOT NULL,
    `sku_id` VARCHAR(50) NOT NULL,
    `qty_returned` INT NOT NULL,
    `refund_amount` DECIMAL(12,2) NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `store_id` VARCHAR(50) DEFAULT NULL,
    `till_id` VARCHAR(50) DEFAULT NULL,
    `business_date` DATE NOT NULL,
    PRIMARY KEY (`return_id`, `line_no`),
    KEY `ix_no_receipt_return_mobile` (`mobile`),
    CONSTRAINT `ck_no_receipt_qty`
        CHECK (`qty_returned` >= 1),
    CONSTRAINT `ck_no_receipt_refund`
        CHECK (`refund_amount` >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Note:
-- alembic_version is created and maintained by Alembic.
-- It is intentionally not included in this application schema reference.
