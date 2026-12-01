# RET-CP-02 Project Task 


## 1. Project Overview

RET-CP-02 is a Point of Sale (POS) system designed to manage transactions inside retail stores.

The system helps cashiers create sales, apply discounts, process returns, accept payments, and continue working during network failures. It also helps store managers and finance teams monitor transactions and verify daily sales.

## 2. User Stories and Acceptance Criteria

### F-01: Create a Sale

**User Story:**

As a cashier, I want to create a sale with one or more products so that customers can complete their purchases.

**Acceptance Criteria:**

1. The cashier can add one or more products to a sale.
2. Each product must have a valid SKU, quantity, and unit price.
3. The quantity must be at least 1.
4. The system calculates subtotal, discounts, GST, and grand total correctly.
5. Each transaction must have a unique transaction ID.
6. Submitting the same transaction ID again must not create a duplicate sale.

### F-02: Discounts and Manager Approval

**User Story:**

As a cashier, I want to apply discounts within my allowed limits and request manager approval for higher discounts so that pricing rules are followed.

**Acceptance Criteria:**

1. Cashiers can apply a line discount up to 10% without approval.
2. The total bill discount can be up to 15% without approval.
3. Discounts above these limits require manager ID, PIN, and a reason.
4. The system rejects discounts without valid manager approval.
5. Approved discounts are recorded in the approval log.

### F-03: Returns with Receipt

**User Story:**

As a cashier, I want to process product returns using the original receipt so that customers receive the correct refund.

**Acceptance Criteria:**

1. The cashier must provide the original transaction ID.
2. The system checks the quantity originally purchased.
3. Customers cannot return more items than they purchased.
4. Returns are allowed only within 30 days of the original sale date.
5. Invalid returns are rejected with a clear error message.

### F-04: Returns without Receipt

**User Story:**

As a cashier, I want to process returns without a receipt using the customer's mobile number so that valid returns can still be handled safely.

**Acceptance Criteria:**

1. The customer's mobile number is mandatory.
2. The maximum no-receipt return amount is ₹2,000 per mobile number per calendar day.
3. Returns above ₹1,000 require manager PIN approval.
4. The system rejects returns that exceed the daily limit.
5. The system records manager-approved returns.

### F-05: Payment and Tenders

**User Story:**

As a cashier, I want to accept different payment methods so that customers can pay conveniently.

**Acceptance Criteria:**

1. The system supports cash, card, UPI, and gift card payments.
2. The system checks that the total payment covers the bill amount.
3. The system calculates the correct balance and cash change.
4. Change is provided only for cash payments.
5. Full card numbers must never be stored or logged.
6. Card payments use secure payment gateway tokens.

### F-06: Offline Operation

**User Story:**

As a cashier, I want to continue processing sales when the internet connection is unavailable so that store operations are not interrupted.

**Acceptance Criteria:**

1. Completed offline sales are saved in a local SQLite queue.
2. Offline transactions are marked with `offline = true`.
3. The system supports up to 5,000 transactions or 4 hours of offline operation, whichever comes first.
4. When the limit is reached, the system displays an offline limit warning.
5. Card and UPI payments are blocked after the offline limit, but cash payments are allowed.

### F-07: Transaction Synchronisation

**User Story:**

As a store manager, I want offline transactions to synchronise with the central system when the internet connection returns so that all sales records remain updated.

**Acceptance Criteria:**

1. The system uploads offline transactions in batches of up to 500.
2. Batches containing more than 500 transactions are rejected.
3. The system checks transaction IDs to prevent duplicate records.
4. Already synchronised transactions are listed as duplicates.
5. Invalid transactions are added to a rejected list with reasons.

### F-08: End-of-Day Reconciliation

**User Story:**

As a store manager or finance user, I want to compare sales, refunds, and payment amounts at the end of the day so that I can identify differences in transaction records.

**Acceptance Criteria:**

1. The system calculates the total completed sales amount.
2. The system subtracts refunds from completed sales.
3. The system compares the result with payment amounts after deducting change.
4. The system displays the difference between the amounts.
5. Any mismatch is reported for further investigation.

### F-09: Void a Transaction

**User Story:**

As a store manager, I want to cancel an incorrect transaction on the same business day so that billing mistakes can be corrected.

**Acceptance Criteria:**

1. Only an authorised manager can void a transaction.
2. Manager credentials must be validated.
3. Only transactions from the current business date can be voided.
4. The transaction status is changed to `voided`.
5. The system records the void action in the approval log.
6. Transactions from previous business dates cannot be voided.

---

## 3. Feature Summary

| Feature ID |        Feature Name       |        Main User          |
|    F-01    | Create a Sale             |   Cashier                 |
|    F-02    | Discounts                 |   Cashier / Manager       |
|    F-03    | Returns with Receipt      |   Cashier                 |
|    F-04    | Returns without Receipt   |   Cashier / Manager       |
|    F-05    | Payments and Tenders      |   Cashier                 |
|    F-06    | Offline Operation         |   Cashier                 |
|    F-07    | Synchronisation           |   Store Manager           |
|    F-08    | End-of-Day Reconciliation |   Finance / Store Manager |
|    F-09    | Transaction Void          |   Store Manager           |

## 4. Project Modules

The project follows a modular structure:

- `till/` – Handles sales at the store till and local operations.
- `central/` – Handles central transaction processing.
- `domain/` – Contains business rules such as totals, discounts, returns, and tenders.
- `sync/` – Handles offline transaction synchronisation.
- `reports/` – Generates reports and reconciliation details.
- `tests/` – Contains automated tests.
- `docs/` – Stores project documentation.

# Conclusion:
This task helped me understand how Agile and Scrum concepts are applied to a real-world POS project. I learned how different features support cashiers, store managers, and finance teams in retail operations.