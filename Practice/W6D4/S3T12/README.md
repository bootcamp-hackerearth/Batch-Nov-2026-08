# S3-T12 – CSS3 Core: Selectors & the Box Model

## Project
RET-CP-02 – POS & In-Store Transaction Management

## Objective
Implemented a Void Transaction feature in the POS application with manager authentication, confirmation popup, and status messages.

## Implementation

### 1. Flask Routes
Added frontend routes in `pos/api/app.py`:

- `/` – POS Home
- `/transactions` – New Sale
- `/returns` – Returns
- `/void` – Void Transaction

### 2. Separate Frontend Pages
Created separate HTML pages:

- `index.html`
- `transaction.html`
- `return.html`
- `void.html`

### 3. CSS and Static Files
Configured Flask to serve frontend assets using:

```python
static_folder="../frontend",
static_url_path="/static"
```

Linked the shared stylesheet using Flask's `url_for()`.

### 4. Void Transaction Functionality
Created `pos/frontend/js/void.js`.

The feature:
- Accepts transaction ID.
- Accepts manager ID and PIN.
- Allows selection of a void reason.
- Displays a confirmation popup.
- Sends a POST request to the void API.
- Displays success or error messages.

### 5. API Integration
Endpoint:

`POST /api/v1/transactions/{txn_id}/void`

Request fields:

- `manager_id`
- `manager_pin`
- `reason_code`

## Testing and Evidence

### Flask Routes
Verified using:

```bash
python -m flask --app pos.api.app routes
```

All four frontend routes and the existing transaction API routes were registered.

### Successful Void Test

Transaction ID:

`0ffd739d-ab6b-499d-acf9-a73264b0f072`

Manager ID: `M001`

Result:

```json
{
  "manager_id": "M001",
  "message": "Transaction voided successfully",
  "status": "voided",
  "txn_id": "0ffd739d-ab6b-499d-acf9-a73264b0f072"
}
```

### Database Verification

Verified using:

```bash
python -c "from pos.database.connection import SessionLocal; from pos.database.models import Txn; db=SessionLocal(); t=db.query(Txn).filter_by(txn_id='0ffd739d-ab6b-499d-acf9-a73264b0f072').first(); print('Status:',t.status); db.close()"
```

Output:

```text
Status: voided
```

## Outcome

Successfully implemented and tested the POS Void Transaction feature with manager authentication, same-business-day validation, confirmation popup, API integration, and database status update.