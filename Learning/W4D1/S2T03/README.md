## Transaction Table and SQLAlchemy Model

### Objective
Created the MySQL `txn` table and its SQLAlchemy model for the POS project.

### Implementation
- Created `pos/database/models.py`.
- Defined the SQLAlchemy `Txn` model.
- Added UUID primary key generation.
- Added all 12 transaction columns.
- Used `Numeric(12,2)` for monetary fields.
- Added a status CHECK constraint for five permitted statuses.
- Allowed `synced_at` to be NULL.

### Database
- MySQL Server: 8.0.44
- Database: `pos_db`
- Table: `txn`

### Verification
- Successfully generated MySQL DDL.
- Successfully created the actual MySQL table.
- Verified the table using `DESCRIBE txn` and `SHOW CREATE TABLE txn`.
- Added six SQLAlchemy model unit tests.
- All 52 POS unit tests passed.

### Status
Completed – S2-T03.