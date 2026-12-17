POD NO: 08
POD MEMBER : ABEL JORLIN

# RET-CP-02 | POS & In-Store Transaction Management

Our store POS project for UST Pod 08. It does billing, discounts, payments, returns, offline bills and end-of-day cash check.

## Sprint 1

- Bill totals, GST and discount limits (manager pin if limit is crossed)
- Cash, card token, UPI and gift card payments (full 16 digit card number is blocked)
- Returns with receipt (30 days) and without receipt (daily mobile limit)
- Same day manager void
- Offline bill queue saved in JSON and sync batch check
- End-of-day till check
- Menu app in `pos/main.py` and unit tests in `pos/tests/unit/test_1.py`

## Sprint 2

Flask API + MySQL for the POS:

- 5 MySQL tables (`txn`, `txn_line`, `tender`, `approval_log`, `return_line`) using Flask-Migrate
- `/api/v1` routes in 4 blueprints under `pos/central/` (`routes_transactions.py`, `routes_returns.py`, `routes_sync.py`, `routes_reconciliation.py`)
- Input checks, error handlers and CORS
- API tests in `pos/tests/integration/test_api.py`

### API Endpoints

| Method | Path | What it does |
|--------|------|--------------|
| GET | `/api/v1/health` | health check |
| POST | `/api/v1/transactions` | create sale (same `txn_id` again returns old bill, 200) |
| GET | `/api/v1/transactions?store_id=` | list bills with count |
| GET | `/api/v1/transactions/<txn_id>` | 1 bill with lines, tenders, returns |
| POST | `/api/v1/transactions/<txn_id>/returns` | return with receipt |
| POST | `/api/v1/returns/no-receipt` | return without receipt (1000+ needs manager pin, 2000/day limit) |
| POST | `/api/v1/transactions/<txn_id>/void` | same day manager void |
| POST | `/api/v1/sync` | sync offline bill batch (max 500) |
| GET | `/api/v1/reconciliation?store_id=&till_id=&date=` | end of day till check |

Bills are not edited or hard-deleted after save. Wrong bill is cancelled with `/void` (changes status and writes `approval_log`), item refunds go through the return endpoints.

Status codes: 200/201 ok, 400 bad input, 403 needs manager approval, 404 not found, 422 business rule failed (tender short, return rule, void other day).

## Stack

- Python
- Flask, SQLAlchemy, PyMySQL, Flask-Migrate
- MySQL and JSON files
- pytest and mypy

## Project Layout

```text
Batch-Nov-2026-08/
├── pos/
│   ├── domain/
│   ├── till/
│   ├── sync/
│   ├── reports/
│   ├── central/
│   │   ├── __init__.py        # create_app + registers blueprints
│   │   ├── models.py          # 5 tables
│   │   ├── helpers.py         # save_approval shared helper
│   │   ├── routes_transactions.py
│   │   ├── routes_returns.py
│   │   ├── routes_sync.py
│   │   └── routes_reconciliation.py
│   ├── tests/
│   ├── data/
│   ├── config.py
│   └── main.py
├── migrations/                # flask db upgrade files
├── DOCS/
├── requirements.txt
└── README.md
```

## How to Run

```bash
source env/bin/activate

# run tests
pytest -v pos

# type check
mypy pos --ignore-missing-imports

# console menu
python -m pos.main

# api (copy env example first, edit DB url in .env)
cp pos/.env.example .env
export FLASK_APP=pos.central:create_app
flask db upgrade
flask run
```

API runs at `http://127.0.0.1:5000/api/v1`. Demo manager is `M01` with pin `1234`.

## Status

Sprint 1 and Sprint 2 done
