# S1-T33 – POS Offline Queue

## Objective
To implement offline transaction storage for a POS application using Python and SQLite.

## Description
When the central service is unavailable, the POS application can store completed transactions locally. These transactions can be retrieved later and marked as synced.

## Technologies Used
- Python 3
- SQLite
- Python `sqlite3` module

## File Structure

```text
pos/
├── domain/
│   └── models.py
└── till/
    ├── offline_queue.py
    └── README.md

offline.db
```

## Features Implemented

1. Create an SQLite database.
2. Create a table to store offline transactions.
3. Save transaction details in the database.
4. Retrieve stored transactions.
5. Prevent duplicate transaction IDs.
6. Identify pending offline transactions.
7. Mark transactions as synced.

## How to Run

Open CMD or Git Bash in the project root folder.

Run:

```bash
python -m pos.till.offline_queue
```

## Expected Output

```text
POS Offline Queue
Pending transactions: []
```

The pending list is empty when there are no transactions waiting for synchronization.

## Testing Performed

- Tested database creation.
- Tested transaction insertion.
- Verified stored transaction details.
- Tested duplicate transaction handling.
- Tested pending transaction retrieval.
- Tested updating transaction sync status.

## Limitations

- Syncing is simulated locally.
- Connection to the actual central service is not implemented.
- The database is stored locally in `offline.db`.

## Status

Basic offline transaction storage and queue operations implemented successfully.