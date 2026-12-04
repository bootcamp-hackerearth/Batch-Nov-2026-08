# RET-CP-02: Product Backlog – User Stories & Acceptance Criteria (F-01 to F-09)

**Project:** RET-CP-02 – POS & In-Store Transaction Management  
**Sprint / Task:** Sprint 1 – W1D2 (`S1-T06`)  
**Reference Documents:** `RET-CP-02-BRD v1.0` & `RET-CP-02-TDD v1.0`  

---

## F-01: Create a Sale
- **User Story:** As a **Cashier**, I want to create a sale with one or more line items (`sku_id`, `qty`, GST-inclusive `unit_price`, optional `line_discount_pct`) and tenders so that customers can check out quickly with accurate GST and total calculations.
- **Module / Endpoint:** `pos/domain/totals.py` | `POST /api/v1/transactions` (with `Idempotency-Key = txn_id`)
- **Acceptance Criteria:**
  1. Each sale line requires a valid `sku_id`, `qty >= 1`, GST-inclusive `unit_price` (INR, 2 decimals), and optional `line_discount_pct` (`0` to `100`).
  2. All monetary amounts are computed internally in integer paise (`R-06`) and displayed to 2 decimal places using TDD Algorithm 1:
     - `gross = qty * unit_price`
     - `discount = round(gross * line_discount_pct / 100)`
     - `line_total = gross - discount`
     - `tax_component = round(line_total * tax_rate / (100 + tax_rate))`
  3. Posting with a unique `txn_id` returns `HTTP 201` (`{txn_id, grand_total, tax_total}`); re-posting the same `txn_id` is idempotent and returns `HTTP 200` without duplicating the transaction.
  4. **Test Reference:** `T-01` (`qty=2`, `unit_price=1180.00`, `discount=10%`, `tax_rate=18` → `gross=2360.00`, `discount=236.00`, `line_total=2124.00`, `tax_component=324.00`).

---

## F-02: Discounts & Manager Approval
- **User Story:** As a **Cashier**, I want to apply item or cart discounts within my authorized threshold and request manager approval when exceeding limits so that promotional pricing is honored while preventing unauthorized margin loss.
- **Module / Table:** `pos/domain/discounts.py` | `approval_log`
- **Acceptance Criteria:**
  1. A cashier can apply a line discount up to **10%** (`R-01`) and a total cart discount up to **15%** of subtotal (`R-02`) without manager approval.
  2. Any line discount `> 10%` or total discount `> 15%` requires valid `manager_id`, `manager_pin`, and a reason code from: `price_match`, `damaged`, `loyalty_goodwill`, or `other`.
  3. Attempting to exceed discount limits without valid manager credentials is rejected with `HTTP 403`.
  4. Approved overrides write an audit entry to `approval_log` (`action = discount_override`, `manager_id`, `reason_code`, `created_at`).

---

## F-03: Returns with Receipt
- **User Story:** As a **Cashier**, I want to process item returns against an original sale receipt within the valid return window so that customers receive accurate refunds without over-returning items.
- **Module / Endpoint:** `pos/domain/returns.py` | `POST /api/v1/transactions/{txn_id}/returns`
- **Acceptance Criteria:**
  1. The return must reference an existing `original_txn_id` and specify returned `line_no` and `qty_returned` (`>= 1`).
  2. For every returned line, `qty_returned` must not exceed `qty_sold - qty_already_returned`; exceeding this rejects with `HTTP 422` (`T-04`).
  3. Returns are permitted only within **30 calendar days** of the original sale's `business_date` (`R-03`); older transactions reject with `HTTP 422`.
  4. Successful partial returns transition the original transaction status to `partially_returned`, and full returns transition it to `returned`, returning `HTTP 201` (`{return_id, refund_amount}`).

---

## F-04: Returns without Receipt
- **User Story:** As a **Cashier**, I want to process no-receipt returns linked to a customer's mobile number within daily monetary and approval limits so that walk-in returns are handled safely under store loss-control rules.
- **Module / Endpoint:** `pos/domain/returns.py` | `POST /api/v1/returns/no-receipt`
- **Acceptance Criteria:**
  1. Customer mobile number is mandatory for every no-receipt return.
  2. Cumulative no-receipt returns for a single mobile number cannot exceed **2,000 INR per calendar day** (`R-04`); exceeding this rejects with `HTTP 403`.
  3. Any single no-receipt return **above 1,000 INR** requires valid `manager_id` and `manager_pin` (`R-04`), logging `action = return_no_receipt` in `approval_log`.
  4. **Test Reference:** `T-05` (1,500 INR no-receipt return without PIN returns `HTTP 403`; with valid PIN returns `HTTP 201`).

---

## F-05: Tenders & Payment Settlement
- **User Story:** As a **Cashier**, I want to settle a sale using one or more supported payment tenders (cash, card, UPI, gift card) and calculate exact cash change so that every completed sale balances to the paisa and complies with PCI-DSS.
- **Module / Table:** `pos/domain/tenders.py` | `tender`
- **Acceptance Criteria:**
  1. Supported tender methods are `cash`, `card` (payment gateway token only), `upi` (gateway reference), and `gift_card` (card number & balance check).
  2. Full card numbers must **never** be stored, logged, or transmitted (`R-07` / PCI-DSS v4.0); only gateway tokens or last 4 digits of gift cards are stored in `reference`.
  3. A sale completes only when `sum(tender.amount) - change == grand_total` (`R-08`); if `sum(tenders) < grand_total`, reject with `HTTP 422` (`tender short`) and insert no transaction (`T-02`).
  4. Change is issued **only for cash** (`change = cash_tender - cash_due` when `cash_tender > cash_due`, else `0`).

---

## F-06: Offline Mode Operation
- **User Story:** As a **Cashier**, I want the till to continue processing sales in a local SQLite queue when central connectivity drops so that store checkout never halts during network outages.
- **Module / Config:** `pos/till/` | `OFFLINE_MAX_TXNS = 5000`, `OFFLINE_MAX_HOURS = 4`
- **Acceptance Criteria:**
  1. When central services are unreachable, completed sales are marked `offline = true` (`synced_at = null`) and persisted in the till's local SQLite queue.
  2. Offline trading remains active up to **5,000 queued transactions** or **4 hours** of offline duration, whichever occurs first (`R-05`).
  3. Once either offline limit is reached, the till displays `"Offline limit reached, contact store manager"` and blocks `card` and `upi` tenders while still allowing `cash` (`T-06`).

---

## F-07: Batch Synchronisation & Deduplication
- **User Story:** As a **Store Manager / System Operator**, I want queued offline transactions to batch-sync automatically upon reconnection without creating duplicate records so that central sales and inventory data stay accurate.
- **Module / Endpoint:** `pos/sync/` | `POST /api/v1/sync`
- **Acceptance Criteria:**
  1. Upon reconnection, the till uploads queued transactions in batches of **up to 500 transactions** (`HTTP 400` if batch size `> 500`).
  2. Deduplication is keyed by client-generated `txn_id` (UUID): new valid transactions are inserted atomically and counted under `accepted`, already-synced `txn_id`s are skipped and listed under `duplicates` (`T-03`), and invalid records are listed under `rejected` with reasons.
  3. 100% of offline transactions reconcile within **1 hour** of connectivity restoration (`BRD Section 12 KPI`).

---

## F-08: End-of-Day Reconciliation
- **User Story:** As a **Finance Analyst / Store Manager**, I want an automated end-of-day reconciliation report comparing net sales against net tenders per till and business date so that cash shortages or settlement discrepancies are immediately flagged.
- **Module / Endpoint:** `pos/reports/reconciliation.py` | `GET /api/v1/reconciliation?store_id=&till_id=&date=`
- **Acceptance Criteria:**
  1. For a given `store_id`, `till_id`, and `business_date`, the system verifies: `sum(completed grand_total) - sum(refunds) == sum(tender.amount) - sum(change_given)`.
  2. Returns `HTTP 200` with `{difference, exceptions[]}` (or `HTTP 404` for an unknown store or till).
  3. Any non-zero variance is surfaced in `exceptions[]` for investigation (`T-07`: totals `10,000.00`, tenders `9,950.00`, no change → `difference = 50.00` + exception row).

---

## F-09: Same-Day Transaction Void
- **User Story:** As a **Store Manager**, I want to void an erroneous completed sale on the same business day with my credentials and a reason code so that mistakes are reversed cleanly with a full audit trail.
- **Module / Endpoint:** `pos/domain/` | `POST /api/v1/transactions/{txn_id}/void`
- **Acceptance Criteria:**
  1. Only an authenticated manager (`manager_id` + valid `manager_pin`) can void a transaction (`HTTP 403` if not a manager).
  2. A completed sale can only be voided on the **same `business_date`** (`T-08`: voiding a prior day's sale returns `HTTP 422`).
  3. Voiding transitions the transaction status from `completed` to `voided` and writes an audit record to `approval_log` (`action = void`, `manager_id`, `reason_code`, `created_at`).
