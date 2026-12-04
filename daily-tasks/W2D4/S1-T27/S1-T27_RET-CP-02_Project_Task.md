
# W2D4 – RET-CP-02 Project Task

## S1-T27 – Classes & Objects (OOP Introduction)

### 1. Objective

Implement F-02 Discounts and F-03 Returns with Receipt in the RET-CP-02 POS application.

The objective is to apply Python OOP and existing business logic to realistic retail transaction management.

### 2. F-02 – Discounts

**Requirement:** A cashier may give a line discount of up to 10%.

File implemented:

`pos/domain/discounts.py`

Functions implemented:

- `validate_cashier_discount()`
- `calculate_line_discount()`

Features:

- Accepts discounts from 0% to 10%.
- Rejects negative discounts.
- Rejects discounts above 10%.
- Calculates the discount amount using Decimal.
- Uses ROUND_HALF_UP for monetary rounding.
- Represents monetary amounts in paise.

Example:

- Original line amount: ₹1,000
- Discount percentage: 10%
- Discount amount: ₹100
- Final amount: ₹900

### 3. F-03 – Returns with Receipt

**Requirement:** A return references the original transaction and lists the lines and quantities returned.

File implemented:

`pos/domain/returns.py`

Existing functions:

- `calculate_refund_amount()`
- `create_return_line()`

New function:

- `validate_return_receipt()`

Features:

- Validates whether the original transaction exists.
- Checks whether the transaction ID matches the original receipt.
- Ensures the original receipt contains transaction lines.
- Checks that the transaction lines belong to the original receipt.
- Calculates refunds based on the returned quantity.
- Creates return-line records linked to the original transaction.

### 4. Unit Testing

Files created:

- `pos/tests/unit/test_discounts.py`
- `pos/tests/unit/test_return_receipt.py`

F-02 Discounts: 6 tests passed.

F-03 Receipt validation: 5 tests passed.

### 5. Full Project Testing

Command executed:

`python -m pytest pos/tests/unit -v`

Result:

**39 passed**

All POS unit tests passed successfully.

### 6. Learning Outcome

Through this task, I learned and implemented:

- Python classes and objects in a POS project.
- Decimal-based monetary calculations.
- Discount validation and business rules.
- Exception handling using ValueError.
- Receipt-based return validation.
- Return quantity and refund calculations.
- Unit testing using pytest.

### 7. Conclusion

Successfully implemented F-02 Discounts and F-03 Returns with Receipt in RET-CP-02.

The implementation passed all 39 unit tests.
