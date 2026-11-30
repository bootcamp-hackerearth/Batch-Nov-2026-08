**RET-CP-02 – POS User Stories**

**F-01: Create Sale**
As a cashier, I want to create a sales transaction with product details so that I can generate a bill for customers.

**Acceptance Criteria:**

-Each line must have sku_id, qty (greater than or equal to 1), unit_price (GST-inclusive, 2 decimal places), and optional line_discount_pct.

-The system must calculate subtotal, discount_total, tax_total and grand_total according to the defined algorithm.

-The transaction must be idempotent using txn_id.

-Repeated requests with the same txn_id must return HTTP 200 without creating duplicate records.

**F-02: Apply Discounts**
As a cashier, I want to apply discounts to products or transactions so that customers receive eligible offers.

**Acceptance Criteria:**

-Discounts up to 10% per line and 15% overall are allowed without approval.

-Higher discounts require valid manager approval and a reason.

-Approved discounts must be recorded in the approval log.

**F-03: Return With Receipt**
As a cashier, I want to process returns using the original receipt so that customers can return eligible purchased products.

**Acceptance Criteria:**

-The system must identify the original transaction.

-Returned quantity must not exceed the available purchased quantity.

-Returns must be completed within 30 days of purchase.


**F-04: Return Without Receipt**
As a cashier, I want to process returns without a receipt using customer identification so that eligible customers can return products.

**Acceptance Criteria:**

-Customer mobile number must be provided.

-Daily returns must not exceed ₹2,000 per mobile number.

-Returns above ₹1,000 require manager PIN approval.


**F-05: Manage Payment Tenders**
As a cashier, I want to accept different payment methods so that customers can pay conveniently.

**Acceptance Criteria:**

-The system must support cash, card, UPI and gift card payments.

-Payment totals must match the transaction amount.

-Full card numbers must never be stored or logged.


**F-06: Offline Operation**
As a cashier, I want to continue processing transactions during network outages so that store operations are not interrupted.

**Acceptance Criteria:**

-Offline transactions must be stored in a local SQLite queue.

-Offline operation is limited to 5,000 transactions or four hours.

-After the limit, card and UPI must be blocked while cash remains allowed.


**F-07: Synchronization**
As a store manager, I want offline transactions to synchronize with the central system when connectivity is restored so that transaction data remains consistent.

**Acceptance Criteria:**

-Transactions must synchronize in batches of up to 500.

-Duplicate transactions must be identified using txn_id.

-Invalid transactions must be rejected with a reason.


**F-08: End-of-Day Reconciliation**
As a store manager, I want to reconcile daily sales, refunds and payments so that I can verify the store's financial records.

**Acceptance Criteria:**

-The system must calculate total sales, refunds and payments.

-The system must identify and report differences.

-Reconciliation results must be available through the API.


**F-09: Void Transaction**
As a manager, I want to void an eligible transaction so that incorrect transactions can be cancelled with proper authorization.

**Acceptance Criteria:**

-Only authorized managers can void transactions.

-Only transactions from the same business date can be voided.

-The transaction status and approval log must be updated.

