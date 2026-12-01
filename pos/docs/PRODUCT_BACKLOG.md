
# RET-CP-02: Product Backlog – User Stories & Acceptance Criteria

**Project:** RET-CP-02 – POS & In-Store Transaction Management

**Sprint / Task:** Sprint 1 – W1D2 (S1-T06)

**Reference Documents:**
- RET-CP-02-BRD v1.0
- RET-CP-02-TDD v1.0

---

## Objective

To define user stories and acceptance criteria for all nine
functional requirements (F-01 to F-09) of the POS system.

---

## F-01: Create a Sale

**User Story:**

As a Cashier, I want to create a sale with one or more line items
and tenders so that customers can check out quickly with accurate
GST and total calculations.

**Module:** `pos/domain/totals.py`

**Endpoint:** `POST /api/v1/transactions`

**Acceptance Criteria:**

1. Each sale line must contain a valid `sku_id`.
2. Quantity must be greater than or equal to 1.
3. Unit price must be GST-inclusive and stored in INR with two
   decimal places.
4. Optional `line_discount_pct` must be between 0 and 100.
5. All monetary calculations must use integer paise (R-06).
6. Calculate the following using TDD Algorithm 1:

   - gross = qty * unit_price
   - discount = round(gross * line_discount_pct / 100)
   - line_total = gross - discount
   - tax_component = round(line_total * tax_rate / (100 + tax_rate))

7. A new transaction with a unique `txn_id` must return HTTP 201.
8. Reposting the same `txn_id` must not create duplicate transactions
   and must return HTTP 200.
9. The response must contain `txn_id`, `grand_total`, and `tax_total`.

**Test Reference:** T-01

Example:
- Quantity = 2
- Unit price = ₹1,180.00
- Discount = 10%
- GST rate = 18%
- Gross = ₹2,360.00
- Discount = ₹236.00
- Line total = ₹2,124.00
- Tax component = ₹324.00

---

## F-02: Discounts & Manager Approval

**User Story:**

As a Cashier, I want to apply item or cart discounts within my
authorized threshold and request manager approval when exceeding
limits so that promotional pricing is honored while preventing
unauthorized margin loss.

**Module:** `pos/domain/discounts.py`

**Table:** `approval_log`

**Acceptance Criteria:**

1. Cashiers can apply line discounts up to 10% without manager approval (R-01).
2. Total cart discounts up to 15% of subtotal are allowed without approval (R-02).
3. Line discounts above 10% require manager approval.
4. Cart discounts above 15% require manager approval.
5. Manager approval requires valid `manager_id`, `manager_pin`,
   and a reason code.
6. Allowed reason codes are:
   - `price_match`
   - `damaged`
   - `loyalty_goodwill`
   - `other`
7. Attempts to exceed discount limits without valid manager credentials
   must return HTTP 403.
8. Approved overrides must create an audit entry in `approval_log`.
9. The audit entry must contain:
   - action = `discount_override`
   - manager_id
   - reason_code
   - created_at

---

## F-03: Returns with Receipt

**User Story:**

As a Cashier, I want to process item returns against an original
sale receipt within the valid return window so that customers
receive accurate refunds without over-returning items.

**Module:** `pos/domain/returns.py`

**Endpoint:** `POST /api/v1/transactions/{txn_id}/returns`

**Acceptance Criteria:**

1. A return must reference an existing `original_txn_id`.
2. Each return must specify the original `line_no`.
3. `qty_returned` must be greater than or equal to 1.
4. Returned quantity must not exceed the quantity sold minus the
   quantity already returned.
5. Exceeding the available return quantity must return HTTP 422 (T-04).
6. Returns are permitted only within 30 calendar days of the
   original sale's `business_date` (R-03).
7. Returns older than 30 days must return HTTP 422.
8. Successful partial returns must update the original transaction
   status to `partially_returned`.
9. Full returns must update the original transaction status to `returned`.
10. Successful returns must return HTTP 201 with `return_id`
    and `refund_amount`.

**Test Reference:** T-04 – Over-return quantity validation.

---

## F-04: Returns without Receipt

**User Story:**

As a Cashier, I want to process no-receipt returns linked to
a customer's mobile number within daily monetary and approval
limits so that walk-in returns are handled safely under store
loss-control rules.

**Module:** `pos/domain/returns.py`

**Endpoint:** `POST /api/v1/returns/no-receipt`

**Acceptance Criteria:**

1. Customer mobile number is mandatory for every no-receipt return.
2. Cumulative no-receipt returns for one mobile number cannot
   exceed ₹2,000 per calendar day (R-04).
3. Exceeding the daily limit must return HTTP 403.
4. Any single no-receipt return above ₹1,000 requires valid
   `manager_id` and `manager_pin`.
5. Approved returns must be recorded in `approval_log`.
6. The audit action must be `return_no_receipt`.

**Test Reference:** T-05

Example:
- Return amount = ₹1,500
- Without manager PIN = HTTP 403
- With valid manager PIN = HTTP 201

---

## F-05: Tenders & Payment Settlement

**User Story:**

As a Cashier, I want to settle a sale using one or more supported
payment tenders and calculate exact cash change so that every
completed sale balances accurately and complies with PCI-DSS.

**Module:** `pos/domain/tenders.py`

**Table:** `tender`

**Acceptance Criteria:**

1. The system must support the following payment methods:
   - Cash
   - Card
   - UPI
   - Gift card
2. Card payments must use payment gateway tokens only.
3. UPI payments must use gateway references.
4. Gift card payments must validate card number and available balance.
5. Full card numbers must never be stored, logged, or transmitted
   (R-07 / PCI-DSS v4.0).
6. Only gateway tokens or permitted masked references must be stored.
7. A sale can be completed only when:

   `sum(tender.amount) - change == grand_total`

8. If total tender is less than the grand total, return HTTP 422.
9. An insufficient-tender transaction must not be inserted (T-02).
10. Change must be issued only for cash payments.

**Test Reference:** T-02 – Insufficient tender validation.

---

## F-06: Offline Mode Operation

**User Story:**

As a Cashier, I want the till to continue processing sales in
a local SQLite queue when central connectivity drops so that
store checkout never halts during network outages.

**Module:** `pos/till/`

**Configuration:**

- `OFFLINE_MAX_TXNS = 5000`
- `OFFLINE_MAX_HOURS = 4`

**Acceptance Criteria:**

1. When central services are unreachable, completed sales must
   be marked `offline = true`.
2. `synced_at` must remain null until synchronization succeeds.
3. Offline transactions must be persisted in a local SQLite queue.
4. Offline trading must remain active up to 5,000 queued transactions
   or 4 hours of offline duration, whichever occurs first (R-05).
5. When either limit is reached, display:

   `Offline limit reached, contact store manager`

6. Once the limit is reached, card and UPI tenders must be blocked.
7. Cash payments must still be allowed.

**Test Reference:** T-06 – Offline limit and payment restrictions.

---

## F-07: Batch Synchronisation & Deduplication

**User Story:**

As a Store Manager / System Operator, I want queued offline
transactions to batch-sync automatically upon reconnection
without creating duplicate records so that central sales and
inventory data stay accurate.

**Module:** `pos/sync/`

**Endpoint:** `POST /api/v1/sync`

**Acceptance Criteria:**

1. Upon reconnection, the till must upload queued transactions
   in batches of up to 500 transactions.
2. Batch sizes greater than 500 must return HTTP 400.
3. Deduplication must use client-generated `txn_id` (UUID).
4. New valid transactions must be inserted atomically.
5. Accepted transactions must be listed under `accepted`.
6. Already-synced transactions must be skipped and listed under
   `duplicates`.
7. Invalid records must be listed under `rejected` with reasons.
8. All offline transactions must reconcile within one hour
   of connectivity restoration (BRD Section 12 KPI).

**Test Reference:** T-03 – Transaction deduplication.

---

## F-08: End-of-Day Reconciliation

**User Story:**

As a Finance Analyst / Store Manager, I want an automated
end-of-day reconciliation report comparing net sales against
net tenders per till and business date so that cash shortages
or settlement discrepancies are immediately flagged.

**Module:** `pos/reports/reconciliation.py`

**Endpoint:**

`GET /api/v1/reconciliation?store_id=&till_id=&date=`

**Acceptance Criteria:**

1. Reconciliation must use `store_id`, `till_id`, and `business_date`.
2. The system must verify:

   `sum(completed grand_total) - sum(refunds) == sum(tender.amount) - sum(change_given)`

3. Successful reconciliation requests must return HTTP 200.
4. The response must contain `difference` and `exceptions[]`.
5. Unknown stores or tills must return HTTP 404.
6. Any non-zero variance must be recorded in `exceptions[]`
   for investigation.

**Test Reference:** T-07

Example:
- Sales total = ₹10,000.00
- Tender total = ₹9,950.00
- Change = ₹0.00
- Difference = ₹50.00
- Expected result: An exception row must be generated.

---

## F-09: Same-Day Transaction Void

**User Story:**

As a Store Manager, I want to void an erroneous completed sale
on the same business day with my credentials and a reason code
so that mistakes are reversed cleanly with a full audit trail.

**Module:** `pos/domain/`

**Endpoint:** `POST /api/v1/transactions/{txn_id}/void`

**Acceptance Criteria:**

1. Only an authenticated manager can void a transaction.
2. Valid `manager_id` and `manager_pin` are mandatory.
3. Non-manager users or invalid credentials must receive HTTP 403.
4. A completed sale can only be voided on the same `business_date`.
5. Voiding a transaction from a previous business day must
   return HTTP 422.
6. The transaction status must change from `completed` to `voided`.
7. An audit record must be created in `approval_log`.
8. The audit record must contain:
   - action = `void`
   - manager_id
   - reason_code
   - created_at

**Test Reference:** T-08 – Previous-day transaction void validation.

---

## Summary of Functional Requirements

| Feature ID | Feature Name | Module |
|---|---|---|
| F-01 | Create a Sale | domain/totals.py |
| F-02 | Discounts & Manager Approval | domain/discounts.py |
| F-03 | Returns with Receipt | domain/returns.py |
| F-04 | Returns without Receipt | domain/returns.py |
| F-05 | Tenders & Payment Settlement | domain/tenders.py |
| F-06 | Offline Mode Operation | till/ |
| F-07 | Batch Synchronisation & Deduplication | sync/ |
| F-08 | End-of-Day Reconciliation | reports/reconciliation.py |
| F-09 | Same-Day Transaction Void | domain/ |

---

## Project Status

- [x] Initial project folder structure created.
- [x] Problem statement documented.
- [x] Nine functional user stories defined.
- [x] Acceptance criteria documented.
- [ ] User stories added to pod GitHub Projects board.
- [ ] Development and testing pending.

**Project:** RET-CP-02 – POS & In-Store Transaction Management

**Sprint:** Sprint 1 – W1D2 (S1-T06)
