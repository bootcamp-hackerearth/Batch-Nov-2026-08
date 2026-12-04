# W3D4 – Exceptions, Context Managers & Type Hints

## Project: RET-CP-02 – POS & In-Store Transaction Management

### 1. Overview

This task focuses on implementing Python concepts such as exception handling, context managers and type hints in the existing POS application.

The objective is to improve error handling, resource management and code readability.

### 2. Concepts Implemented

**Exception Handling**
- Used try and except blocks to handle errors.
- Used ValueError for invalid inputs and business rule violations.
- Used else and finally blocks in the application workflow.
- Handled invalid transactions and return operations.

**Context Managers**
- Context managers are used to manage resources safely.
- The `with` statement helps ensure resources are properly released.
- Database and file operations should be verified for context manager usage.

**Type Hints**
- Added type annotations to function parameters and return values.
- Used types such as int, str, list, dict and Optional.
- Improved code readability and maintainability.

### 3. POS Business Requirements

| Requirement | Description |
|---|---|
| R-04 | No-receipt return limit of ₹2,000 per mobile number per calendar day, with manager approval above ₹1,000 per return |
| R-05 | Offline limit of 5,000 transactions or 4 hours, whichever comes first |
| R-06 | All monetary values stored and calculated in integer paise |
| R-07 | Store only payment gateway tokens, not full card details |
| R-08 | Sale completed only when total tenders exactly match the grand total |

### 4. Existing POS Modules

- `pos/config.py` – POS configuration values.
- `pos/domain/returns.py` – Return validation and refund calculation.
- `pos/domain/tenders.py` – Payment and tender validation.
- `pos/domain/models.py` – Transaction models.
- `pos/reports/reconciliation.py` – End-of-day reconciliation.
- `main.py` – POS command-line application.

### 5. Example of Type Hints

```python
def calculate_total(price: int, quantity: int) -> int:
    return price * quantity
```

The function accepts integer values and returns an integer result.

### 6. Running the Application

```bash
python main.py
```

### 7. Testing

Run the unit tests:

```bash
python -m unittest discover -s pos/tests/unit -v
```

Previous test result: 44 tests passed.

### 8. Conclusion

W3D4 applies Python exception handling, context managers and type hints to the existing POS application. These concepts help make the application safer, clearer and easier to maintain.

