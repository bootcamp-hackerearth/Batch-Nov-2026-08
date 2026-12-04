# RET-CP-02: POS & In-Store Transaction Management

## Problem Statement
Point-of-sale terminals run on aging systems that do not share real-time
stock or customer data with other channels. Tills go offline during network
outages, and cashier errors on discounts and returns are hard to detect.

## Impact
Offline tills and inconsistent transactions cost sales, create
reconciliation work and weaken loss control.

## Objectives
- Keep stores transacting through network outages with safe offline mode
- Enforce discount and return rules consistently at every till

## Scope
Sale, return, discount and tender handling at the till; offline transaction
queueing and end-of-day reconciliation.

## Setup
    git clone <repo-url>
    cd <repo>
    git checkout <your-branch>
    python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
    pip install -r requirements.txt

## Run the tests
    python -m pytest -q

## Demo
    python -m pytest -v -k test_t0     # acceptance tests T-01 to T-08
    
## Project structure

```text
pos/
  till/                 till application and local queue (F-06)
  central/              central API (sections api)
  domain/               totals.py, tenders.py, discounts.py, returns.py (algorithms and rules)
  sync/                 batch sync and deduplication (F-07)
  reports/              reconciliation.py (F-08)
  tests/unit/           T-01, T-02, T-04, T-05, T-07, T-08
  tests/integration/    T-03, T-06
  data/sample/          sample_sku.csv 
```
