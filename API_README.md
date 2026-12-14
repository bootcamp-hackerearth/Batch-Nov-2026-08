# RET-CP-08 – POS Central API

## 1. Project Overview

**Project:** POS & In-Store Transaction Management  
**Sprint:** Sprint 2  
**Sub-domain:** Omnichannel Commerce  
**Backend:** Python, Flask, SQLAlchemy  
**Database:** MySQL 8  
**Migration:** Flask-Migrate  
**API Testing:** Postman  

This application provides REST APIs for managing POS transactions, receipt returns, no-receipt returns, transaction voids, offline synchronization, and end-of-day reconciliation.

## 2. Project Setup

### Prerequisites
- Python 3.10+
- MySQL Server 8
- Git
- Postman

### Install dependencies

```powershell
pip install Flask Flask-SQLAlchemy Flask-Migrate PyMySQL python-dotenv
```

### Configure environment variables

Configure the following in `pos/.env`:

- `SECRET_KEY`
- `DATABASE_URL`
- `MANAGER_PIN`

Do not commit actual passwords, secret keys, or manager PINs to Git.

### Run database migrations

```powershell
flask --app run.py db upgrade
```

### Start the API server

```powershell
python run.py
```

Base URL:

`http://127.0.0.1:5000`

Health check:

`GET /api/v1/health`

## 3. API Endpoints

### 3.1 Create Transaction

**Method:** POST  
**Endpoint:** `/api/v1/transactions`

Creates a completed POS transaction.

**Headers:**
- `Content-Type: application/json`
- `Idempotency-Key: <UUID>`

**Success:** 201 Created  
**Duplicate:** 200 OK  
**Invalid request:** 400  
**Tender mismatch:** 422  
**Manager approval required:** 403

### 3.2 Receipt Return

**Method:** POST  
**Endpoint:** `/api/v1/transactions/{txn_id}/returns`

Processes a return against an existing receipt.

Validates:
- Original transaction existence.
- 30-day return window.
- Previously returned quantities.
- Remaining quantity available for return.
- Refund tender details.

**Success:** 201 Created  
**Validation failure:** 422

### 3.3 No-Receipt Return

**Method:** POST  
**Endpoint:** `/api/v1/returns/no-receipt`

Processes a return without an original receipt.

Validates:
- 10-digit Indian mobile number.
- Daily ₹2,000 mobile-based return limit.
- Manager approval for refunds exceeding ₹1,000.
- Store, till, and business date.

**Success:** 201 Created  
**Limit or approval failure:** 403

### 3.4 Void Transaction

**Method:** POST  
**Endpoint:** `/api/v1/transactions/{txn_id}/void`

Voids an eligible completed transaction with manager approval.

Validates:
- Transaction status is completed.
- Transaction belongs to the current business date.
- Manager PIN and approval details.

The transaction is updated to `voided`; it is not deleted.

**Success:** 200 OK  
**Invalid approval:** 403  
**Transaction validation failure:** 422

### 3.5 Offline Synchronization

**Method:** POST  
**Endpoint:** `/api/v1/sync`

Synchronizes offline POS transactions with the central database.

Features:
- Maximum 500 transactions per batch.
- Duplicate detection using transaction IDs.
- Tracks synced, duplicate, and rejected transactions.

**Success:** 200 OK  
**Invalid batch:** 400

### 3.6 End-of-Day Reconciliation

**Method:** GET  
**Endpoint:** `/api/v1/reconciliation`

**Query parameters:**
- `store_id`
- `till_id`
- `date`

Provides sales, refunds, net sales, tender totals, difference, and balance status for the requested store, till, and business date.

**Success:** 200 OK  
**Missing or invalid parameters:** 400  
**Unknown store or till:** 404

## 4. Database Tables

The central database uses the following tables:

- `txn`
- `txn_line`
- `tender`
- `approval_log`
- `return_line`
- `no_receipt_return`
- `alembic_version`

## 5. API Testing

Postman collection:

`RET-CP-08_POS_Central_API.postman_collection.json`

The collection includes:

1. Create Transaction
2. Receipt Return
3. No Receipt Return
4. Void Transaction
5. Offline Sync
6. End of Day Reconciliation

Acceptance scenarios T-01 to T-08 were tested during Sprint 2 implementation.

The full pytest suite was also executed successfully during development.

## 6. Important Business Rules

- Transaction tender total must match the grand total.
- Discounts exceeding configured thresholds require manager approval.
- Receipt returns are permitted within 30 days.
- Returned quantity cannot exceed the remaining sold quantity.
- No-receipt returns are limited to ₹2,000 per mobile number per calendar day.
- No-receipt refunds exceeding ₹1,000 require manager approval.
- Only eligible completed transactions can be voided on the same business date.
- Offline synchronization supports batches of up to 500 transactions.

## 7. Security

- Database credentials and manager PIN are stored in environment variables.
- Secret values must not be committed to Git.
- Manager approval is validated by the central API.

