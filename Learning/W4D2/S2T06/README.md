## S2-T06 – Transaction Line and Tender Models

### Objective
Created SQLAlchemy models and MySQL tables for transaction line items and payment details in the POS system.

### 1. Transaction Line (`txn_line`)

Stores individual products associated with a transaction.

| Column | Data Type | Description |
|---|---|---|
| txn_id | UUID | Transaction ID; foreign key |
| line_no | INTEGER | Line number |
| sku_id | TEXT | Product identifier |
| qty | INTEGER | Product quantity |
| unit_price | NUMERIC(10,2) | Price per unit |
| line_discount_pct | NUMERIC(5,2) | Line discount percentage |
| tax_rate | INTEGER | Applicable tax rate |
| line_total | NUMERIC(12,2) | Final line amount |

**Constraints:**
- Composite primary key: `txn_id`, `line_no`.
- Foreign key references `txn.txn_id`.
- Quantity must be at least 1.
- Discount must be between 0 and 100.
- Tax rate must be 5, 12, 18, or 28.

### 2. Tender (`tender`)

Stores payment details associated with a transaction.

| Column | Data Type | Description |
|---|---|---|
| txn_id | UUID | Transaction ID; foreign key |
| seq | INTEGER | Payment sequence number |
| method | VARCHAR(20) | Payment method |
| amount | NUMERIC(12,2) | Payment amount |
| reference | TEXT | Gateway token or gift card reference |

**Constraints:**
- Composite primary key: `txn_id`, `seq`.
- Foreign key references `txn.txn_id`.
- Payment method must be cash, card, upi, or gift_card.
- Reference is nullable.
- Full card numbers must never be stored.

### 3. Database Verification

Database: `pos_db`

Successfully created and verified:
- `txn`
- `txn_line`
- `tender`

Verified using MySQL `SHOW TABLES`, `DESCRIBE`, and `SHOW CREATE TABLE`.

### 4. Unit Testing

Added:
- `test_txn_line_model.py`
- `test_tender_model.py`

Verification command:

```bash
python -m pytest pos/tests/unit -v
```

Result: **65 tests passed**.

### 5. Completion Status

- [x] Created TxnLine SQLAlchemy model.
- [x] Created Tender SQLAlchemy model.
- [x] Added primary key and foreign key constraints.
- [x] Added check constraints.
- [x] Created MySQL tables.
- [x] Verified table structures.
- [x] Added unit tests.
- [x] Full POS unit test suite passed.