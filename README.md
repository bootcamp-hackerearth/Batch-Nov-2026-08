# RET-CP-08 – POS Central API
### RET-CP-08 | POS & In-Store Transaction Management
**Sprint:** Sprint 2 – Flask API & Database  
**Sub-domain:** Omnichannel Commerce

## 1. Project Overview

The POS Central API is a Python-based REST API application developed using Flask to manage centralized Point of Sale transactions.

The application extends the Sprint 1 CLI-based POS system by introducing a centralized backend and MySQL database.

The system supports transaction creation, retrieval, updating, cancellation, receipt-based returns, no-receipt returns, transaction voiding, offline synchronization, and end-of-day reconciliation.

It provides structured API endpoints, business-rule validation, database persistence, and duplicate transaction handling.

## 2. Problem Statement

Traditional POS terminals may operate independently, making it difficult to maintain consistent transaction information across stores and tills.

Some common challenges include:

- Limited centralized access to transaction records.
- Difficulty managing sales, returns, and void transactions.
- Incorrect transaction updates and payment mismatches.
- Duplicate transactions during offline synchronization.
- Manual effort in tracking daily sales and reconciling payments.
- Lack of consistent validation between different POS operations.

This project addresses these challenges through a centralized Flask REST API, MySQL database integration, structured validation, and transaction management.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10 | Backend application development |
| Flask | REST API development |
| Flask-SQLAlchemy | ORM and database interaction |
| MySQL 8 | Central transaction database |
| Flask-Migrate | Database schema migrations |
| Alembic | Database migration management |
| PyMySQL | MySQL database connectivity |
| python-dotenv | Environment configuration |
| pytest | Application and business-rule testing |
| Postman | API testing |
| Git & GitHub | Version control |

## 4. Current Features

### 4.1 Flask REST API Development

- Developed REST API endpoints using Flask.
- Implemented an application factory pattern.
- Organized API functionality using Flask Blueprints.
- Configured environment-based application settings.
- Implemented a health-check endpoint.
- Used appropriate HTTP methods and response status codes.

### 4.2 Transaction Management – CRUD Operations

Implemented Create, Read, Update, and Delete operations for POS transactions.

**Create (POST)**
- Create new POS transactions.
- Generate transaction records with unique UUIDs.
- Validate transaction lines and payment details.
- Calculate subtotal, discounts, taxes, and grand total.
- Support idempotency using the `Idempotency-Key` header.

**Read (GET)**
- Retrieve transaction details using transaction ID.
- Display transaction information, line items, and tenders.

**Update (PUT/PATCH)**
- Update eligible open transactions.
- Recalculate transaction totals after updates.
- Prevent modifications to completed transactions.

**Delete (DELETE)**
- Cancel eligible open transactions.
- Update the transaction status to cancelled instead of physically deleting the database record.

### 4.3 Transaction Validation and Business Rules

- Validate incoming JSON request payloads.
- Validate product quantities and discount percentages.
- Validate supported payment methods.
- Validate tender amounts and payment references.
- Check whether tender totals match the transaction grand total.
- Require manager approval when configured discount thresholds are exceeded.
- Prevent invalid transaction state changes.

### 4.4 Receipt-Based Return Management

- Process returns against existing transactions.
- Validate the original transaction.
- Enforce the configured 30-day return period.
- Validate previously returned quantities.
- Prevent returning more than the remaining sold quantity.
- Calculate refund amounts.
- Store return information in the MySQL database.

### 4.5 No-Receipt Return Management

- Process returns without an original receipt.
- Validate the customer's 10-digit mobile number.
- Apply a ₹2,000 daily return limit per mobile number.
- Require manager approval for returns exceeding ₹1,000.
- Store no-receipt return details in the database.

### 4.6 Transaction Void

- Void eligible completed transactions.
- Validate the same-business-day requirement.
- Require manager PIN verification and a reason.
- Record approval information.
- Change the transaction status to voided instead of deleting the original record.

### 4.7 Offline Transaction Synchronization

- Provide a central API endpoint to receive offline transactions.
- Support batches containing up to 500 transactions.
- Identify duplicate transaction IDs.
- Validate transaction details before synchronization.
- Separate accepted, duplicate, and rejected transactions.
- Store accepted transactions in the central MySQL database.

### 4.8 End-of-Day Reconciliation

- Retrieve transactions based on store, till, and business date.
- Calculate sales totals.
- Account for refunds and voided transactions according to the reconciliation logic.
- Calculate net sales.
- Compare net sales with net tender totals.
- Report reconciliation differences and balance status.

### 4.9 Database Management

- Integrated Flask-SQLAlchemy with MySQL 8.
- Created ORM models for transaction-related entities.
- Used relationships between transactions, transaction lines, tenders, returns, and approval logs.
- Managed database schema changes using Flask-Migrate and Alembic.
- Persisted transaction information in the central database.

### 4.10 CORS Configuration

- Implemented Cross-Origin Resource Sharing (CORS).
- Configured allowed frontend origins.
- Configured supported HTTP methods and request headers.
- Verified that permitted origins receive appropriate CORS response headers.
- Prevented browser access from unapproved origins through CORS policy.

## 5. Business Rules

| Rule | Description |
|---|---|
| Transaction ID | Unique UUID for each transaction |
| Idempotency | Prevent duplicate transaction creation using an idempotency key |
| Transaction update | Only eligible open transactions can be updated |
| Transaction delete | Eligible open transactions are cancelled, not physically deleted |
| Tender validation | Tender total must match the transaction grand total |
| Discount approval | Manager approval above configured discount limits |
| Receipt return | Return within the configured 30-day period |
| Return quantity | Cannot exceed the remaining sold quantity |
| No-receipt return | ₹2,000 daily limit per mobile number |
| No-receipt approval | Manager approval above ₹1,000 |
| Void transaction | Same-business-day validation and manager approval |
| Offline synchronization | Maximum 500 transactions per batch |

*These rules reflect the current Sprint 2 implementation and project configuration.*

## 6. Project Structure

```text
Batch-Nov-2026-08-Sprint-2/
│
├── pos/
│   ├── .env
│   │
│   └── central/
│       ├── __init__.py
│       ├── config.py
│       ├── extensions.py
│       ├── test_db.py
│       ├── test_transaction_service.py
│       │
│       ├── models/
│       │   ├── __init__.py
│       │   ├── txn.py
│       │   ├── txn_line.py
│       │   ├── tender.py
│       │   ├── approval_log.py
│       │   ├── return_line.py
│       │   └── no_receipt_return.py
│       │
│       ├── routes/
│       │   ├── transaction_routes.py
│       │   ├── no_receipt_return_routes.py
│       │   ├── sync_routes.py
│       │   └── reconciliation_routes.py
│       │
│       └── services/
│           └── transaction_service.py
│
├── migrations/
│
├── run.py
├── pytest.ini
├── .gitignore
└── README.md
```

*This is a representative structure. Retain additional files and folders present in the repository.*

## 7. Installation and Setup

### Prerequisites

- Python 3.10 or above
- MySQL Server 8
- Git
- Postman
- Visual Studio Code (recommended)

### Step 1: Clone the repository

```powershell
git clone https://github.com/bootcamp-hackerearth/Batch-Nov-2026-08.git
```

### Step 2: Navigate to the Sprint 2 project directory

```powershell
cd Batch-Nov-2026-08-Sprint-2
```

### Step 3: Create a virtual environment

```powershell
python -m venv .venv
```

### Step 4: Activate the virtual environment

```powershell
.venv\Scripts\Activate.ps1
```

### Step 5: Install dependencies

```powershell
pip install Flask Flask-SQLAlchemy Flask-Migrate PyMySQL python-dotenv pytest flask-cors
```

Install any additional dependencies specified in the project's requirements file, if present.

## 8. Environment Configuration

Create a `.env` file inside the `pos/` directory.

Example configuration:

```env
SECRET_KEY=your_secret_key
DATABASE_URL=mysql+pymysql://username:password@localhost:3306/pos_central
MANAGER_PIN=your_manager_pin
```

Update the database username and password according to your local MySQL configuration.

Do not commit database credentials, secret keys, or manager PINs to GitHub.

## 9. Database Setup and Migrations

### Step 1: Create the MySQL database

```sql
CREATE DATABASE pos_central;
```

### Step 2: Apply database migrations

Run from the project root:

```powershell
flask --app run.py db upgrade
```

### Step 3: Verify database connectivity

```powershell
python -m pos.central.test_db
```

### Step 4: Verify database tables

Connect to MySQL and execute:

```sql
USE pos_central;
SHOW TABLES;
```

The database contains the following application tables:

```text
txn
txn_line
tender
approval_log
return_line
no_receipt_return
alembic_version
```

## 10. Running the Application

Start the Flask API server from the project root:

```powershell
python run.py
```

Base URL:

```text
http://127.0.0.1:5000
```

### Health Check

**Method:** GET

```text
/api/v1/health
```

This endpoint verifies that the Flask API is running.

## 11. API Endpoints

| Operation | HTTP Method | Endpoint |
|---|---|---|
| Health Check | GET | `/api/v1/health` |
| Create Transaction | POST | `/api/v1/transactions` |
| Get Transaction | GET | `/api/v1/transactions/{txn_id}` |
| Update Transaction | PUT/PATCH | `/api/v1/transactions/{txn_id}` |
| Delete Transaction | DELETE | `/api/v1/transactions/{txn_id}` |
| Receipt Return | POST | `/api/v1/transactions/{txn_id}/returns` |
| No-Receipt Return | POST | `/api/v1/returns/no-receipt` |
| Void Transaction | POST | `/api/v1/transactions/{txn_id}/void` |
| Offline Sync | POST | `/api/v1/sync` |
| Reconciliation | GET | `/api/v1/reconciliation` |

### Important API Response Codes

| Status Code | Meaning |
|---|---|
| 200 | OK |
| 201 | Created |
| 400 | Bad Request |
| 403 | Forbidden |
| 404 | Not Found |
| 405 | Method Not Allowed |
| 422 | Unprocessable Entity |
| 500 | Internal Server Error |

The exact response code depends on the endpoint and validation scenario.

## 12. API Testing

Postman is used to test the Flask REST API endpoints.

**Postman Collection:**

`RET-CP-08_POS_Central_API.postman_collection.json`

The collection covers:

1. Create Transaction
2. Get Transaction
3. Update Transaction
4. Delete Transaction
5. Receipt Return
6. No-Receipt Return
7. Void Transaction
8. Offline Synchronization
9. End-of-Day Reconciliation

Testing includes:

- Successful transaction creation.
- Retrieving stored transaction details.
- Updating eligible open transactions.
- Rejecting updates to completed transactions.
- Cancelling eligible transactions.
- Invalid request validation.
- Tender mismatch validation.
- Duplicate transaction detection.
- Return and void validation.
- Synchronization and reconciliation responses.

### Run Automated Tests

Run the complete test suite:

```powershell
python -m pytest
```

Run tests with detailed output:

```powershell
python -m pytest -v
```

The business-rule and transaction validation tests were executed successfully during development.

## 13. Current Sprint Status

### Sprint 2 – Flask API & MySQL Database

The implementation focuses on:

- Flask REST API development.
- Application factory and Blueprint organization.
- Transaction CRUD operations.
- Request and business-rule validation.
- SQLAlchemy ORM integration.
- MySQL database persistence.
- Database migrations using Flask-Migrate.
- Receipt and no-receipt return APIs.
- Transaction voiding with manager approval.
- Offline synchronization and duplicate detection.
- End-of-day reconciliation.
- CORS configuration.
- Postman API testing.
- Automated testing using pytest.

## 14. Security

- Database credentials are maintained in environment variables.
- Manager PIN is configured through environment variables.
- Manager approval is validated by the backend.
- CORS is configured to allow approved frontend origins.
- Sensitive configuration values are excluded from version control.

## 15. Expected Outcome

The Sprint 2 implementation provides a centralized POS backend that enables transaction management through REST APIs and stores transaction information in a MySQL database.

It improves transaction consistency through structured CRUD operations, business-rule validation, duplicate detection, return management, transaction voiding, and end-of-day reconciliation.

It also establishes the backend foundation for future frontend integration and further omnichannel POS enhancements.

---

**Project:** RET-CP-08 – POS & In-Store Transaction Management  
**Sub-domain:** Omnichannel Commerce  
**Current Implementation:** Sprint 2 – Flask REST API & MySQL Database