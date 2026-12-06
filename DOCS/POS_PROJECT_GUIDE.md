# RET-CP-02 POS Project Guide (For PPT & Viva)

A simple, plain-English guide to how every part of our POS system works.

---

## 1. How the Whole System Flows

1. The cashier scans items and enters payments in the CLI (pos/cli.py) or store service (pos/till/sale_service.py).

2. calc_totals (pos/domain/totals.py) adds up the item prices, applies discounts, separates GST, and calculates the final bill in paise.

3. If any item has more than 10% discount or the whole bill has more than 15% discount, allow_discount (pos/domain/discounts.py) asks for a manager ID, PIN, and reason code.

4. make_tender and validate_tender (pos/domain/tenders.py) check the payment method (cash, card token, UPI, or gift card), block real 16-digit card numbers, and calculate cash change.

5. If the store is online, SalesStore.create_sale saves the completed bill.

6. If the store is offline, OfflineQueue.enqueue (pos/till/offline_queue.py) saves the bill into a JSON file and enforces the 5,000 transaction / 4 hour offline limit.

7. When internet returns, sync_offline (pos/sync/sync_service.py) sends batches of up to 500 bills to the server, retries if network drops, and dedup_batch (pos/sync/dedup.py) skips duplicates.

8. After the sale, cashiers or managers can process returns (pos/domain/returns.py), void same-day bills (pos/till/void_services.py), or run end-of-day reconciliation (pos/reports/reconciliation.py).

**Important Money Rule (R-06):**
Every rupee amount is converted to integer paise inside the code (for example, 1180.00 INR becomes 118000 paise) so decimal rounding errors never happen. It is converted back to 2 decimals only when printing.

---

## 2. How Each Feature (F-01 to F-09) Works

### F-01: Create a Sale
Where: pos/till/sale_service.py (SalesStore.create_sale) and pos/domain/totals.py (calc_totals)

- Takes: cashier ID, list of items (Txn_line), list of payments (Tender), and optional transaction ID.
- How it works:
  - Checks if that txn_id already exists. If yes, returns the old bill without creating a duplicate (idempotency).
  - Calls calc_totals to compute subtotal, discount_total, tax_total, and grand_total.
  - Calls allow_discount if discounts exceed cashier limits.
  - Calls validate_tender to make sure payments cover the bill.
  - Saves the completed Txn, lines, and tenders.
- Returns: dictionary with txn, change, approval_log, and created (True or False).

---

### F-02: Discounts & Manager Override
Where: pos/domain/totals.py (calc_totals) and pos/domain/discounts.py (allow_discount)

- Rules (R-01, R-02): Cashier can give up to 10% on one item and 15% on the total bill.
- Takes: txn_id, needs_approval flag, manager ID, manager PIN, and reason code (verified against Config.MANAGER_PINS).
- How it works:
  - Returns None if discount is within limits.
  - If over limits, checks manager PIN (raises ApprovalRequiredError if missing or wrong).
  - Checks reason code is one of: price_match, damaged, loyalty_goodwill, other.
- Returns: Approval_log object with action set to discount_override.

---

### F-03: Returns with Receipt
Where: pos/domain/returns.py (return_with_receipt)

- Rules (R-03): Allowed only within 30 days of the original sale date, and return quantity cannot exceed quantity bought minus already returned.
- Takes: original Txn, original Txn_line list, already returned counts, requested return items, and today's return date.
- How it works:
  - Blocks return if bill is voided or older than 30 days (raises ReturnRuleError).
  - Checks each item's return quantity against remaining bought quantity.
  - Calculates refund in integer paise and updates original bill status to partially_returned or returned.
- Returns: dictionary with return_id, refund_amount, and list of ReturnLine objects.

---

### F-04: Returns Without Receipt
Where: pos/domain/returns.py (return_no_receipt)

- Rules (R-04): Must have a 10-digit customer mobile number. Daily limit is 2,000 INR per mobile. Any return above 1,000 INR needs a manager PIN.
- Takes: mobile number, refund amount in paise, amount already refunded today, and optional manager ID/PIN.
- How it works:
  - Checks mobile has at least 10 digits.
  - Blocks if daily total crosses 2,000 INR (raises ApprovalRequiredError).
  - Checks manager PIN if refund is above 1,000 INR and creates an Approval_log.
- Returns: dictionary with return_id, refund_amount, return_lines, and approval_log.

---

### F-05: Tenders & Payment Validation
Where: pos/domain/tenders.py (make_tender and validate_tender)

- Rules (R-07, R-08): Allowed methods are cash, card (gateway token only), upi (gateway ref), and gift_card (balance check, stores only last 4 digits).
- make_tender:
  - Blocks any 13 to 16 digit card number with PciViolationError so real card numbers are never stored or logged.
  - Verifies gift card balance and keeps only the last 4 digits.
- validate_tender:
  - Adds all payments together. If total is less than grand_total, raises TenderShortError ("tender short").
  - Gives change only for cash overpayments (non-cash tenders cannot exceed grand_total).
  - Checks sum of tenders minus change equals grand_total.
- Returns: dictionary with sum_tenders, cash_due, and change.

---

### F-06: Offline Operation
Where: pos/till/offline_queue.py (BaseQueue and OfflineQueue) and pos/till/json_store.py (save_json, load_json)

- Rules (R-05): Till saves completed bills locally in a JSON file when offline. Limit is 5,000 transactions or 4 hours offline, whichever comes first.
- How it works:
  - BaseQueue handles basic JSON reading and writing.
  - OfflineQueue inherits from BaseQueue and overrides enqueue to check limits first.
  - is_limit_reached checks if queue length >= 5,000 or oldest bill is >= 4 hours old.
  - If limit is reached and customer uses card or upi, raises OfflineLimitError ("Offline limit reached, contact store manager"). Cash is still allowed.
- Other helpers: get_batch(limit=500) grabs bills to sync; remove_synced deletes uploaded bills.

---

### F-07: Synchronisation & Deduplication
Where: pos/sync/dedup.py (dedup_batch) and pos/sync/sync_service.py (sync_offline, post_batch)

- How it works:
  - sync_offline pulls up to 500 bills from OfflineQueue and sends them via post_batch (with 3 retries and 5s timeout).
  - dedup_batch checks every bill in a batch:
    - Rejects batches larger than 500 bills.
    - If txn_id was already saved before, adds it to duplicates and skips it.
    - Checks totals with calc_totals; valid new bills go to accepted, mismatched ones go to rejected.
  - Removes accepted and duplicate bills from the local JSON queue and writes a log line.
- Returns: dictionary with accepted, duplicates, and rejected lists.

---

### F-08: End-of-Day Reconciliation
Where: pos/reports/reconciliation.py (Money and reconcile_till)

- How it works:
  - Uses Money class dunder methods (addition, subtraction, string formatting) in paise.
  - Formula: (Total Completed Sales - Total Refunds) minus (Total Tenders - Total Change).
  - If the difference is not zero, creates an exception entry showing expected vs actual totals.
- Returns: dictionary with difference (paise), difference_inr (formatted string), and exceptions list.

---

### F-09: Void Transaction
Where: pos/till/void_services.py (void_sale)

- How it works:
  - Checks manager ID and PIN (raises ApprovalRequiredError if invalid).
  - Checks transaction status is completed and business_date matches today (raises ReturnRuleError if from another day).
  - Changes txn.status to voided.
- Returns: Approval_log object with action set to void.

---

## 3. Supporting Files & Data Models

### pos/config.py
Reads till settings from .env or .env.example using load_env_file and stores them in Config (STORE_ID, TILL_ID, OFFLINE_MAX_TXNS, OFFLINE_MAX_HOURS, LINE_DISCOUNT_LIMIT_PCT, TOTAL_DISCOUNT_LIMIT_PCT, NO_RECEIPT_DAILY_LIMIT_INR, MANAGER_PINS).

### pos/domain/models.py
Defines the 5 core data classes matching the PDF tables:
- Txn: Bill header (txn_id, store_id, till_id, cashier_id, business_date, status, totals, offline, synced_at).
- Txn_line: One item row on a bill (sku_id, qty, unit_price, line_discount_pct, tax_rate, line_total). Validates tax rate is 5, 12, 18, or 28.
- Tender: One payment row (method, amount, reference).
- Approval_log: Audit record for overrides, high-value no-receipt returns, and voids.
- ReturnLine: Returned item details and refund_amount.
- Helpers: to_paise converts rupees to paise; to_rupees formats paise with 2 decimals.

### pos/domain/exceptions.py
Defines custom domain errors inheriting from PosError:
- TenderShortError (payment too low)
- OfflineLimitError (5,000 txns / 4 hours reached)
- ApprovalRequiredError (missing or wrong manager PIN, or daily limit reached)
- PciViolationError (full card number passed instead of token)
- ReturnRuleError (expired 30-day window, qty too high, voided bill, or wrong-day void)
- SyncError (network or server error during offline sync)

### pos/cli.py
Command-line interface built with argparse. Supports two commands:
- sale: create a sale from terminal flags and print total + change.
- reconcile: run end-of-day reconciliation check and print difference + exceptions.

---

## 4. Four Key Concepts Explained (From One File: pos/sync/sync_service.py)

During your presentation, you can open pos/sync/sync_service.py (with pos/domain/exceptions.py) and show all 4 concepts right there:

### 1. Custom Domain Exceptions
- Where: SyncError from pos/domain/exceptions.py, raised inside post_batch.
- What it is: Creating our own named error classes instead of generic Exception messages.
- Why it matters: When requests fails (timeout or server down), post_batch wraps the low-level error into SyncError. The caller immediately knows a sync failure happened and can keep the bills safely queued.

### 2. Context Managers & File I/O
- Where: write_sync_log in pos/sync/sync_service.py, and save_json / load_json in pos/till/json_store.py.
- What it is: Opening files using a with block (with open(...) as f).
- Why it matters: Python automatically closes the file when the block finishes, even if an error crashes halfway through, preventing file corruption.

### 3. Type Hints & Static Analysis
- Where: Function parameter and return annotations across sync_service.py (for example, batch: list[dict], timeout: float = 5.0, -> dict).
- What it is: Writing expected types in code and running mypy pos --ignore-missing-imports before running the app.
- Why it matters: Static analysis catches type mismatches, wrong dictionary keys, and missing None checks before bugs happen at runtime.

### 4. Resilient Requests Client
- Where: post_batch function in pos/sync/sync_service.py.
- What it is: An HTTP client designed to survive temporary network drops instead of failing on the first try.
- How it works:
  1. Loops up to tries = 3 times so temporary drops are retried automatically.
  2. requests.post(..., timeout=5.0) limits waiting to 5 seconds so the till never hangs forever.
  3. resp.raise_for_status() treats HTTP 4xx and 5xx errors as failures.
  4. If all retries fail, it raises SyncError cleanly with the last error details.
