# RET-CP-02 Project Task (S1-T12)

## Objective

To implement Python classes for the transaction header and transaction line models in the POS and In-Store Transaction Management project.

## Implementation

### 1. Transaction Model

Created a Transaction class to represent the txn table.

Fields implemented:
- txn_id
- store_id
- till_id
- cashier_id
- business_date
- status
- subtotal
- discount_total
- tax_total
- grand_total
- offline
- synced_at

### 2. TransactionLine Model

Created a TransactionLine class to represent the txn_line table.

Fields implemented:
- txn_id
- line_no
- sku_id
- qty
- unit_price
- line_discount_pct
- tax_rate
- line_total

### 3. Validation

- Checked required transaction identifiers.
- Validated transaction status.
- Checked that line number and quantity are valid.
- Validated product SKU.
- Checked discount percentage and GST rate.
- Prevented negative monetary values.

### 4. Testing

Used Python's built-in `unittest` module to test:
- Transaction creation.
- Invalid transaction status.
- Transaction line creation.
- Invalid quantity.
- Invalid discount percentage.



