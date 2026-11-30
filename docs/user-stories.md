## User stories (F-01 to F-09)

**F-01 Create a sale**
As a cashier, I want to create a sale with one or more lines and one or more tenders, so that checkout is fast and totals are correct.
- Given a line with qty 2, unit_price 1180.00, discount 10% and tax rate 18, when totals are computed, then gross = 2360.00, discount = 236.00, line_total = 2124.00 and tax_component = 324.00 (T-01).
- Given a line with qty below 1, when the sale is created, then it is rejected.
- Money is computed in paise (R-06) and shown with 2 decimals.

**F-02 Discounts**
As a store manager, I want discounts above the cashier limit to need my approval, so that unauthorised discounts are reduced.
- Given a line discount of 10% or less and a total discount of 15% or less of the subtotal, when the sale is created, then no approval is needed.
- Given a line discount above 10%, or a total above 15%, when it is submitted without manager id, PIN and reason code, then the API returns 403 (BRD AC-02).
- Reason codes: `price_match`, `damaged`, `loyalty_goodwill`, `other`.
- Given a valid approval, then a `discount_override` row is written to `approval_log`.

**F-03 Returns with receipt**
As a cashier, I want to return items against an original receipt, so that refunds are traceable.
- Given sold qty 2 and return qty 3, when the return is submitted, then it returns 422 (T-04).
- Given the sale is older than 30 days, when a return is submitted, then it returns 422 (R-03).
- Given some quantity is returned, then the status becomes `partially_returned`, and `returned` once all quantity is back.

**F-04 Returns without receipt**
As a cashier, I want to process a return without a receipt for an identified customer, within controlled limits.
- Given no mobile number, then the return is not allowed.
- Given a return of 1,500 INR without a manager PIN, then it returns 403, and with a valid PIN the return is created (T-05).
- Given a customer's returns for the day exceed 2,000 INR, then the return returns 403 (R-04).
- A `return_no_receipt` row is written to `approval_log` when a manager approves.

**F-05 Tenders**
As a cashier, I want to take payment by cash, card, UPI or gift card, so that I can settle any sale.
- Given grand_total 2124.00 and a cash tender of 2000.00, then it returns 422 "tender short" and no transaction is saved (T-02).
- Change is given only for cash.
- Given a card payment, then only the gateway token is stored, never a full card number (R-07).

**F-06 Offline operation**
As a cashier, I want to keep selling when the network is down, so that the store never stops trading.
- Given the central service is unreachable, when a sale completes, then it is stored in the local SQLite queue and the till continues to trade (BRD AC-01).
- Given the queue has reached 5,000 transactions or 4 hours, then the till shows "Offline limit reached, contact store manager" and refuses card and UPI, while cash is still allowed (T-06).

**F-07 Synchronisation**
As a finance user, I want queued offline transactions posted without duplicates, so that records are accurate.
- Given a batch of up to 500 transactions, when connectivity returns, then they are posted to `POST /api/v1/sync`. A batch above 500 returns 400.
- Given the same `txn_id` is posted twice, then the second appears in `duplicates` and there is one row in the txn table (T-03).
- Given a transaction fails validation, then it appears in `rejected` with a reason.

**F-08 End-of-day reconciliation**
As a finance user, I want a daily reconciliation per till, so that differences are found quickly.
- Given totals of 10,000.00 and tenders of 9,950.00 with no change, then the difference is 50.00 and an exception row is listed (T-07).
- Given an unknown store or till, then it returns 404.

**F-09 Void**
As a store manager, I want to void a completed sale on the same business day, so that mistakes can be reversed.
- Given a sale from the previous business date, when a void is requested, then it returns 422 (T-08).
- Given a non-manager, then it returns 403.
- Given a valid void, then the status becomes `voided` and a `void` row is written to `approval_log`.

