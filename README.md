POD NO: 08
POD MEMBER : ABEL JORLIN

# RET-CP-02 | POS & In-Store Transaction Management

This is our store POS project for UST Pod 08. It handles billing, discounts, payments, returns, offline bills, and end-of-day cash checks.

## What is Done (Sprint 1)

- Bill totals, GST calculation, and discount limit checks (with manager PIN override)
- Cash, card token, UPI, and gift card payments (blocks full 16-digit card numbers)
- Returns with receipt (within 30 days) and without receipt (daily mobile limit)
- Same-day manager void
- Offline bill queue saved in JSON and sync batch check
- End-of-day till check
- Simple menu app in `pos/main.py` and unit tests in `pos/tests/unit/test_1.py`

## Sprint 2 (Currently Working On)

Connecting the project to a Flask API and MySQL database:

- Creating MySQL tables (`txn`, `txn_line`, `tender`, `approval_log`, `return_line`)
- Building the `/api/v1` endpoints in `pos/central/`
- Adding input validation, error handling, and CORS
- Setting up Flask-Migrate and testing all endpoints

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
│   ├── tests/
│   ├── data/
│   ├── config.py
│   └── main.py
├── DOCS/
├── requirements.txt
└── README.md
```

## How to Run

```bash
source env/bin/activate

# run unit tests
pytest -v pos

# run type check
mypy pos --ignore-missing-imports

# run console menu
python -m pos.main
```

## Status

Working on Sprint 2 (Week 4)