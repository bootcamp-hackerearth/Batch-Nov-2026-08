# POS & In-Store Transaction API (RET-CP-08)

Flask REST API and MySQL database for point-of-sale: sales, returns, voids,
offline-till sync and end-of-day reconciliation.

## Setup
```powershell
git clone https://github.com/bootcamp-hackerearth/Batch-Nov-2026-08.git
cd Batch-Nov-2026-08
python -m venv .venv; .venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env        # then fill in SECRET_KEY and the database URLs
```
Create the databases in MySQL (`pos_db`, `pos_test_db`), then:
```powershell
$env:FLASK_APP = "pos.api:create_app"
flask db upgrade              # creates the 5 tables
flask run                     # http://127.0.0.1:5000
```

## Configuration (.env)
| Variable | Meaning |
|---|---|
| SECRET_KEY | Flask secret key |
| DATABASE_URL | SQLAlchemy URL of the real database |
| TEST_DATABASE_URL | Database for tests (name must contain "test"; tables are dropped) |

## Project structure
```text
pos/api/        app factory (__init__), settings, blueprints: transactions, returns, sync, reconciliation
pos/database/   db object, SQLAlchemy models, repository (writes), reports (JOIN queries), schema.sql
pos/domain/     business rules (totals, discounts, tenders, returns, voids) - no Flask, no database
pos/till/ pos/sync/ pos/reports/   offline queue, dedup, reconciliation maths
migrations/     Flask-Migrate history
postman/        Postman collection + environment
```

## Conventions
- Base path `/api/v1`; requests and responses are JSON.
- Money is sent and returned as a string with 2 decimals (`"2124.00"`); stored as DECIMAL(12,2).
- Every error: `{"error": "message"}`.
- `POST /transactions` needs an `Idempotency-Key` header (UUID = txn_id). Repeating it returns 200 and creates nothing new.
- Writes are all-or-nothing: commit, or rollback on any error. Sale rows are locked with `FOR UPDATE` during returns and voids.

## Status codes
| Code | Meaning |
|---|---|
| 200 | OK / idempotent repeat |
| 201 | Created |
| 400 | Invalid input |
| 403 | Manager approval needed, or no-receipt daily limit reached |
| 404 | Sale / store / till not found |
| 422 | Business rule broken (tender short, return > sold, older than 30 days, void on another day) |
| 500 | Unexpected error |

## Endpoints
| Method | Path | Success | Errors |
|---|---|---|---|
| POST | /api/v1/transactions | 201 (200 repeat) | 400, 403, 422 |
| POST | /api/v1/transactions/{txn_id}/returns | 201 | 400, 404, 422 |
| POST | /api/v1/returns/no-receipt | 201 | 400, 403 |
| POST | /api/v1/transactions/{txn_id}/void | 200 | 400, 403, 404, 422 |
| POST | /api/v1/sync | 200 | 400 |
| GET  | /api/v1/reconciliation?store_id=&till_id=&date= | 200 | 400, 404 |

### POST /api/v1/transactions
Header: `Idempotency-Key: <uuid>`
```json
{
  "cashier_id": "C01",
  "lines": [{"sku_id": "SKU001", "qty": 2, "unit_price": "1180.00",
             "line_discount_pct": 10, "tax_rate": 18}],
  "tenders": [{"method": "cash", "amount": "2124.00"}]
}
```
`201`: `{"txn_id": "...", "grand_total": "2124.00", "tax_total": "324.00"}`
Optional: `store_id`, `till_id`, `business_date`, `offline`, `approval {manager_id, manager_pin, reason_code}`.
Discounts above the limit need an approval (R-01/R-02), otherwise `403 manager approval required`.
Tenders not matching the total give `422 tender short`.

### POST /api/v1/transactions/{txn_id}/returns
```json
{"lines": [{"line_no": 1, "qty": 1}], "refund_tender": "cash"}
```
`201`: `{"return_id": "...", "refund_amount": "1062.00"}`

### POST /api/v1/returns/no-receipt
```json
{"mobile": "9876543210",
 "lines": [{"sku_id": "SKU001", "qty": 1, "unit_price": "1500.00"}],
 "manager_id": "M01", "manager_pin": "1234"}
```
`201`: `{"return_id": "...", "refund_amount": "1500.00"}`. Over the daily limit without a manager: `403`.

### POST /api/v1/transactions/{txn_id}/void
```json
{"manager_id": "M01", "manager_pin": "1234", "reason_code": "wrong_entry"}
```
`200`: `{"status": "voided"}`. Only a completed sale on the same business day.

### POST /api/v1/sync
```json
{"transactions": [{"txn_id": "<uuid>", "store_id": "S001", "till_id": "T01",
  "cashier_id": "C01", "business_date": "2026-12-02", "grand_total": "2124.00",
  "lines": [...], "tenders": [...]}]}
```
`200`: `{"accepted": [...], "duplicates": [...], "rejected": [{"txn_id": "...", "reason": "..."}]}` (max 500 per batch).

### GET /api/v1/reconciliation
`200`: `store_id, till_id, date, sales_count, sales_total, refunds_total, tenders_total, change_given, difference, exceptions[{txn_id, difference}]`

## Database
Tables: `txn`, `txn_line`, `tender`, `approval_log`, `return_line` (keys, foreign keys with ON DELETE RESTRICT, CHECK constraints; see `pos/database/schema.sql`).
```text
txn 1──* txn_line 1──* return_line
txn 1──* tender
txn 1──* approval_log   (txn_id NULL only for a no-receipt return)
```
Migrations: `flask db upgrade` / `flask db downgrade base` / `flask db history`.

### Design notes (for the viva)
- **Reconciliation JOINs:** tenders and refunds are summed per sale in subqueries, then LEFT JOINed to `txn`. Joining raw rows would repeat the sale total per row and inflate figures. COALESCE handles sales with no tender or refund.
- **Transactions:** `save_sale` flushes the header, then lines, tenders and the approval, then commits; any error rolls back everything (T-02: nothing saved).
- **Concurrency:** `FOR UPDATE` on the sale row serialises returns and voids; a primary-key conflict on `txn_id` makes duplicate requests idempotent.

## Tests
```powershell
python -m pytest -q                                  # 336 tests, needs TEST_DATABASE_URL
npx newman run postman/pos_acceptance_t01_t08.postman_collection.json -e postman/pos.postman_environment.json
```
Acceptance tests T-01 to T-08 are in `pos/tests/integration/test_acceptance_*.py`.

## Design decisions
- **Schema:** 5 tables in 3NF. `txn` is the header; `txn_line`, `tender` and `approval_log` hold one row per line, payment and approval, keyed by `txn_id` + a sequence number. `return_line` points at the exact sale line it returns, with a composite foreign key. ON DELETE RESTRICT: history is never deleted, a void only changes the status.
- **Constraints do the safety work:** CHECK constraints (discount 0-100, valid tax rates, no card numbers stored, grand_total = subtotal - discount) make bad data impossible even if the application has a bug.
- **Atomic writes:** a sale (header, lines, tenders, approval) is committed together or rolled back together. Each sale in a sync batch has its own SAVEPOINT, so one bad sale does not stop the others.
- **Locking:** returns and voids read the sale with `SELECT ... FOR UPDATE`, so two requests cannot return the same item twice or void and return at the same time.
- **Idempotency:** `txn_id` (the `Idempotency-Key`) is the primary key. A repeated request returns the stored result (200); two simultaneous requests are settled by the primary-key conflict, and the loser returns the stored result.

## API conventions
- Base path `/api/v1`. Requests and responses are JSON (`Content-Type: application/json`).
- Resources are plural nouns: `/transactions`, `/returns`. Actions on one sale are sub-resources: `/transactions/{txn_id}/void`.
- Money is a string with 2 decimals (`"2124.00"`), never a float.
- `POST /transactions` requires an `Idempotency-Key` header (a UUID, used as `txn_id`). A repeat returns `200` with the stored result and creates nothing.
- Every error has the same shape: `{"error": "message", "field": "name"}` (`field` is present for input errors).

| Status | Meaning |
|---|---|
| 200 | OK, or an idempotent repeat |
| 201 | Created |
| 400 | Invalid input (missing or wrong field) |
| 403 | Manager approval needed / no-receipt daily limit |
| 404 | Sale, store or till not found |
| 422 | Business rule broken (tender short, return > sold, sale older than 30 days, void on another day) |
| 500 | Unexpected error (details in the server log only) |