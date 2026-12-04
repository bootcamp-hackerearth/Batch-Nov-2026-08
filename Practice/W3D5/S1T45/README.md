# W3D5 – Testing with pytest & Sprint 1 Project Completion

## Project: RET-CP-02 – POS & In-Store Transaction Management

### 1. Overview

This task focuses on testing the existing POS application using pytest and completing Sprint 1.

The main objective is to verify implemented business logic, identify errors and prepare the application for External Review #1.

### 2. Testing Framework

**pytest** is a Python testing framework used to execute test cases and verify application functionality.

It helps identify errors and ensures that implemented functions produce the expected results.

### 3. Unit Testing

Unit tests are written to verify important POS functions.

Testing areas include:

- Transaction total calculation.
- Discount validation.
- Tender and payment validation.
- Return processing.
- Transaction voiding.
- Offline queue management.
- Duplicate transaction handling.
- End-of-day reconciliation.
- Configuration validation.

Both valid and invalid scenarios should be tested.

### 4. Running pytest

Install pytest:

```bash
python -m pip install pytest
```

Run all unit tests:

```bash
python -m pytest pos/tests/unit -v
```

Run a specific test file:

```bash
python -m pytest pos/tests/unit/test_reconciliation.py -v
```

Run with a detailed summary:

```bash
python -m pytest pos/tests/unit -v -ra
```

### 5. Running the POS Application

```bash
python main.py
```

The application supports:

1. New Sale
2. View Products
3. Process Return
4. Void Transaction
5. View Transaction Details
6. Offline Queue Status
7. End-of-Day Reconciliation

### 6. Sprint 1 Functional Requirements

| Requirement | Description |
|---|---|
| R-01 | Item-level discounts |
| R-02 | Bill-level discounts |
| R-03 | Sales and payment processing |
| R-04 | No-receipt returns |
| R-05 | Offline transaction limits |
| R-06 | Integer paise money calculations |
| R-07 | Secure card token handling |
| R-08 | Exact tender matching |

### 7. Previous Testing Result

The complete unit test suite was previously executed using unittest.

```text
Ran 44 tests
OK
```

All 44 tests passed using unittest discovery.

The complete pytest suite must also be executed and verified for this task.

### 8. Git and Branch Management

Check the current branch:

```bash
git branch
```

Check working changes:

```bash
git status
```

Add and commit the completed changes:

```bash
git add .
git commit -m "Complete Sprint 1 POS implementation and pytest tests"
```

Push the assigned branch:

```bash
git push -u origin HEAD
```

### 9. Sprint 1 Completion Checklist

- [ ] All functional requirements implemented.
- [ ] pytest unit tests completed.
- [ ] All pytest tests passing.
- [ ] POS application runs successfully.
- [ ] Integration verified.
- [ ] Git branch verified.
- [ ] Changes committed.
- [ ] Branch pushed to GitHub.
- [ ] README updated.
- [ ] Demo prepared for External Review #1.

### 10. Conclusion

W3D5 focuses on verifying the existing POS application through automated testing and completing Sprint 1.

The project demonstrates retail transaction workflows, payment validation, returns, voids, offline queue management and end-of-day reconciliation.

The final objective is to deliver a working and tested POS application that is ready for External Review #1.

