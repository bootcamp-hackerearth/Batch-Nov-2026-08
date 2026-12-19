
# SPRINT 2 PROJECT COMPLETION – RETAIL POS

## 1. Sprint 2 Goal

- Complete the required API and database integration work for the Retail POS project.
- Keep the code organized, tested, and committed to the Sprint 2 Git branch.
- Confirm that the API works with the existing central database models.

## 2. Main Project Areas to Check

- Flask app creation and configuration.
- API blueprints and routes.
- SQLAlchemy central models.
- Database connection and schema.
- Request validation and error responses.
- Unit tests and API testing.
- Git commits and final project documentation.

## 3. API Endpoints to Verify

### 1. Create a Transaction

`POST /api/v1/transactions`

- Creates a transaction.

### 2. Return With Receipt

`POST /api/v1/transactions/{txn_id}/returns`

- Creates a return for an existing transaction.
- Validate that returned quantity does not exceed the quantity sold.
- Reject returns outside the 30-day return window.
- Expected validation error: HTTP 422 for invalid quantity or expired return.

### 3. Return Without Receipt

`POST /api/v1/returns/no-receipt`

- Handles a return without a receipt.
- Check the daily no-receipt limit and approval/PIN requirement.
- Expected forbidden response: HTTP 403 when the limit is reached or required approval is missing.

### 4. Void a Transaction

`POST /api/v1/transactions/{txn_id}/void`

- Voids a transaction according to the project rule.
- Verify same-business-day and manager-approval requirements.

### 5. Synchronise Offline Transactions

`POST /api/v1/sync`

- Receives a batch of offline transactions.
- Verify the required batch size and response.

## 4. Important Business Rules to Remember

- Money should be handled accurately using decimal values or integer paise, not floating-point calculations.
- Tender total must equal the transaction grand total.
- Supported tenders: cash, card, UPI and gift card.
- Store only the card gateway token; do not store full card details.
- Line discount limit: 10%.
- Total discount limit: 15%.
- Return window: 30 days.
- Offline queue limit: 5,000 transactions or 4 hours.
- No-receipt return daily limit and approval rules must be enforced.
- Void is allowed only on the same business day with manager approval.

## 5. Useful Commands

### Run All POS Tests

```powershell
python -m pytest POS/tests/ -v
```

### Run a Specific Test File

```powershell
python -m pytest POS/tests/unit/test_central_models.py -v
```

### Check Git Status

```bash
git status
```

### View Branches

```bash
git branch
```

### Add Changes

```bash
git add <file-or-folder>
```

### Commit Changes

```bash
git commit -m "message describing the change"
```

### Push Current Branch

```bash
git push
```



