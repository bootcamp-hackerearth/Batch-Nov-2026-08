
# S1-T33 – RET-CP-02 Project Task
## W3D1 – Inheritance, Method Overriding & Offline Operation

### 1. Objective
Implement F-06 Offline Operation in the RET-CP-02 POS application.

The objective is to ensure that completed transactions are stored locally when the central service is unavailable and synchronized when connectivity becomes available.

### 2. Requirement – F-06 Offline Operation
- Store completed transactions in a local SQLite database when the central service is unavailable.
- Maintain transaction header, line and tender information.
- Keep offline transactions in a pending queue.
- Retrieve pending transactions for synchronization.
- Validate transactions before synchronization.
- Identify duplicate transactions.
- Update transaction status after synchronization.

### 3. Files Created or Updated

**Project implementation:**
- `pos/sync/offline_queue.py`
- `pos/sync/offline_handler.py`
- `pos/sync/sync_service.py`
- `pos/sync/deduplication.py`
- `pos/domain/models.py`

**Unit tests:**
- `pos/tests/unit/test_offline_queue.py`
- `pos/tests/unit/test_offline_handler.py`
- `pos/tests/unit/test_sync_service.py`

### 4. Implementation Details

#### A. SQLite Offline Queue
- Created a local SQLite database.
- Created the `offline_transactions` table.
- Stored transaction details as JSON.
- Stored transaction lines and tenders.
- Added pending transaction retrieval functionality.

#### B. Offline Transaction Handler
- Implemented `process_completed_transaction()`.
- Sends transactions to the central service when available.
- Stores completed transactions locally when the central service is unavailable.
- Initializes the SQLite queue before storing transactions.

#### C. Synchronization Service
- Implemented `convert_pending_transaction()` to reconstruct Python objects from stored JSON.
- Implemented `synchronize_pending_transactions()`.
- Retrieves pending transactions.
- Uses the existing deduplication function to validate transactions.
- Sends accepted transactions through the central service callback.
- Updates transaction statuses.

#### D. Transaction Status Management
Supported statuses:
- `pending`
- `synced`
- `duplicate`
- `rejected`

### 5. Testing and Validation

Tested the following:
- SQLite database and queue creation.
- Offline transaction storage.
- Transaction data preservation.
- Duplicate transaction prevention.
- Validation of transaction lines and tenders.
- Online transaction handling.
- Offline transaction handling.
- Successful synchronization.
- Duplicate detection during synchronization.

**Full unit test execution:**

Command:
```powershell
python -m pytest pos/tests/unit/ -v
```

Result:
- Total tests: 66
- Passed: 66
- Failed: 0

### 6. Outcome
Successfully implemented the basic F-06 offline operation workflow using SQLite.

Completed transactions can be stored locally when the central service is unavailable and processed for synchronization later.

The synchronization workflow uses the existing transaction validation and deduplication logic to prevent duplicate submissions.


### 8. Completion Status
**Completed – 66/66 POS unit tests passed.**
