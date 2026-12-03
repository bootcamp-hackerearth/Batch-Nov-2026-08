# S1-T36 – POS Synchronisation and End-of-Day Reconciliation

## Project
**RET-CP-02: POS and In-Store Transaction Management**

## Objective
To implement transaction synchronisation and end-of-day reconciliation using basic Python concepts.

## Features Implemented

### F-07: Transaction Synchronisation
- Checks transaction IDs to identify duplicates.
- Rejects transactions without transaction IDs.
- Checks the maximum batch size of 500 transactions.
- Validates transaction totals.
- Separates accepted, duplicate and rejected transactions.
- Stores offline transactions using SQLite.

### F-08: End-of-Day Reconciliation


- Calculates the total completed sales.
- Subtracts refunds from completed sales.
- Calculates payment amounts after deducting change.
- Compares the expected and actual amounts.
- Displays the difference and reconciliation status.

## Python Concepts Used
- Functions
- Classes and objects
- Lists and dictionaries
- Sets
- Loops and conditional statements
- Exception handling
- SQLite basics
- Unit testing using `unittest`

## Project Files

```text
pos/
├── domain/
│   └── models.py
├── reports/
│   └── reconciliation.py
├── sync/
│   └── deduplication.py
├── till/
│   └── offline_queue.py
└── tests/
    └── unit/
        ├── test_deduplication.py
        └── test_reconciliation.py
```

## How to Run

Run the unit tests from the project root.

**Deduplication tests:**

```bash
python -m unittest pos.tests.unit.test_deduplication -v
```

**Reconciliation tests:**

```bash
python -m unittest pos.tests.unit.test_reconciliation -v
```

## Test Results

- Deduplication: 3 tests passed.
- Reconciliation: 2 tests passed.

The complete unit test suite was also executed. Some existing model tests still require corrections.

## Implementation Status

- F-07: Basic transaction validation and duplicate detection implemented and tested.
- F-08: End-of-day reconciliation implemented and tested.
- Offline queue: Basic SQLite storage and retrieval implemented.
- HTTP API synchronisation: Pending integration with a central API endpoint.

## Conclusion

This task helped me practise basic Python programming concepts through a practical POS project. I implemented transaction validation, duplicate detection, offline transaction handling and end-of-day reconciliation.