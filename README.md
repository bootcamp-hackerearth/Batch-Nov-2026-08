
# Retail POS System
### RET-CP-08 | POS & In-Store Transaction Management
**Sub-domain:** Omnichannel Commerce

## 1. Project Overview

The Retail POS (Point of Sale) System is a Python-based application designed to manage in-store retail transactions.

The system supports sales processing, product viewing, discounts, payment validation, returns, transaction voiding, offline transaction handling, and end-of-day reconciliation.

The application is currently implemented as a command-line interface (CLI) for Sprint 1.

## 2. Problem Statement

Traditional POS terminals may face challenges such as:

- Limited access to real-time stock and customer information.
- Transaction interruptions when the central service is unavailable.
- Difficulty identifying incorrect discounts and return transactions.
- Manual effort in tracking payments and reconciling daily sales.

This project addresses these challenges through structured transaction processing, business-rule validation, offline transaction storage, and reconciliation.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10 | Application development |
| SQLite | Local offline transaction storage |
| PostgreSQL | Planned central database integration |
| pytest | Unit and application testing |
| Git & GitHub | Version control |
| python-dotenv | Environment configuration |

## 4. Current Features

### 4.1 Sales Management
- Create new sales transactions.
- Generate unique transaction IDs using UUID.
- Add products using SKU and quantity.
- Calculate subtotal, discounts, tax, and grand total.
- Display the final bill.

### 4.2 Product Management
- View available products.
- Load sample product information from CSV.
- Convert product prices into paise for internal calculations.

### 4.3 Discount Management
- Apply line-level discounts.
- Support bill-level discount calculation.
- Validate discount limits.
- Require manager approval when configured discount thresholds are exceeded.

### 4.4 Payment and Tender Validation
Supported payment methods:

- Cash
- Card
- UPI
- Gift Card

The system validates:
- Supported payment methods.
- Positive tender amounts.
- Required payment references.
- Gift card availability and balance.
- Whether the total tender amount covers the transaction.
- Cash change calculation.

Payment gateway processing is not integrated in the current CLI implementation.

### 4.5 Return Management

**Receipt-based returns**
- Validate the original transaction.
- Check the return period.
- Validate the quantity being returned.
- Calculate the refund amount.

**No-receipt returns**
- Capture customer mobile number.
- Validate the mobile number.
- Apply the daily return limit per mobile number.
- Require manager approval when the return amount exceeds the configured threshold.

### 4.6 Transaction Void
- Allow eligible completed transactions to be voided.
- Apply same-business-day validation.
- Require manager approval and a reason.
- Update the transaction status instead of deleting the transaction record.

### 4.7 Offline Transaction Management
- Store offline transactions in a local SQLite database.
- Maintain offline session information.
- Track pending transactions.
- Enforce configured offline transaction-count and time limits.
- Maintain transaction status for synchronization.

### 4.8 Synchronization and Duplicate Detection
- Identify duplicate transaction IDs.
- Separate accepted, duplicate, and rejected transactions.
- Validate transaction lines, tenders, and calculated totals before accepting transactions for synchronization.

Central synchronization is currently represented through Sprint 1 application logic; a live central API integration is not yet demonstrated.

### 4.9 End-of-Day Reconciliation
- Group transactions by till and business date.
- Calculate sales totals.
- Account for refunds and cash change.
- Compare net sales with net tenders.
- Report the reconciliation difference and balanced status.

## 5. Business Rules

| Rule | Description |
|---|---|
| Money calculation | Store money internally in paise |
| Discount approval | Manager approval above configured discount limits |
| Tender validation | Total valid tenders must cover the grand total |
| Receipt return | Return within the configured 30-day period |
| Return quantity | Returned quantity cannot exceed remaining sold quantity |
| No-receipt return | ₹2,000 daily limit per customer mobile |
| No-receipt approval | Manager approval above ₹1,000 per return |
| Void transaction | Same-business-day void with manager approval |
| Offline limit | 5,000 transactions or 4 hours, whichever limit is reached first |

*The limits above reflect the current project configuration and business rules discussed during development.*

## 6. Project Structure

```text
Batch-Nov-2026-08/
│
├── pos/
│   ├── main.py
│   ├── config.py
│   │
│   ├── domain/
│   │   ├── models.py
│   │   ├── totals.py
│   │   ├── tenders.py
│   │   └── ...
│   │
│   ├── till/
│   │   ├── cli.py
│   │   ├── menu.py
│   │   └── product_loader.py
│   │
│   ├── sync/
│   │   ├── offline_queue.py
│   │   ├── deduplication.py
│   │   └── offline_queue.db
│   │
│   ├── reports/
│   │   └── reconciliation.py
│   │
│   └── tests/
│       └── unit/
│
├── sample_sku.csv
├── .env
├── .gitignore
└── README.md
```

*This is a representative structure; retain any additional files and folders present in the repository.*

## 7. Installation and Setup

### Prerequisites
- Python 3.10 or above
- Git

### Step 1: Clone the repository

```bash
git clone https://github.com/bootcamp-hackerearth/Batch-Nov-2026-08.git
```

### Step 2: Navigate to the project directory

```bash
cd Batch-Nov-2026-08
```

### Step 3: Create a virtual environment

```bash
python -m venv .venv
```

### Step 4: Activate the virtual environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

### Step 5: Install dependencies

```bash
pip install pytest python-dotenv
```

Install any additional dependencies listed in the project's requirements file, if present.

## 8. Environment Configuration

Create a `.env` file inside the project directory or at the location expected by the configuration module.

Example configuration:

```env
STORE_ID=STORE001
TILL_ID=TILL001
OFFLINE_MAX_TXNS=5000
OFFLINE_MAX_HOURS=4
LINE_DISCOUNT_LIMIT_PCT=10
TOTAL_DISCOUNT_LIMIT_PCT=15
NO_RECEIPT_DAILY_LIMIT_INR=2000
```

Use the actual values expected by `pos/config.py`. Do not commit credentials or sensitive configuration values to GitHub.

## 9. Running the Application

Run the following command from the repository root:

```bash
python -m pos.main
```

### Main Menu

```text
=============================================
          RETAIL POS SYSTEM
=============================================
1. New Sale
2. View Products
3. Process Return
4. Void Transaction
5. View Transaction Details
6. Offline Queue Status
7. End of Day Reconciliation
0. Exit
=============================================
```

Select the required menu option and follow the CLI prompts.

## 10. Running Tests

Run the complete test suite:

```bash
python -m pytest
```

Run tests with detailed output:

```bash
python -m pytest -v
```

Run a specific test file:

```bash
python -m pytest pos/tests/unit/test_promotion_engine.py -v
```

Run one particular test:

```bash
python -m pytest pos/tests/unit/test_cli.py::test_parse_quantity_zero -v
```

## 11. Current Sprint Status

### Sprint 1 – Python CLI Application

The current implementation focuses on:

- Python-based POS transaction processing.
- Domain models and business-rule validation.
- Discount and tax calculations.
- Payment and tender validation.
- Receipt and no-receipt returns.
- Manager-approved transaction voiding.
- SQLite offline transaction storage.
- Duplicate transaction detection.
- End-of-day reconciliation.
- Unit testing with pytest.

### Future Enhancements

The following are potential next steps:

- Integrate a central PostgreSQL database.
- Develop REST APIs for transaction synchronization.
- Integrate real payment gateway services.
- Implement persistent customer management.
- Add centralized inventory synchronization.
- Introduce authentication and role-based access control.
- Develop a graphical user interface.

## 12. Expected Outcome

The project aims to provide a structured POS solution that improves transaction accuracy, validates retail business rules, supports local offline transaction storage, and simplifies daily reconciliation.

---

**Project:** RET-CP-08 – POS & In-Store Transaction Management  
**Sub-domain:** Omnichannel Commerce  
**Current Implementation:** Sprint 1 – Python CLI Application
