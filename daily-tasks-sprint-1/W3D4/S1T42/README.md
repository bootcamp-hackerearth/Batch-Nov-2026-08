# RET-CP-02 – POS & In-Store Transaction Management

## S1-T42 – Exceptions, Context Managers & Type Hints

### Project Overview
This task focuses on implementing important POS business rules related to returns, offline transaction limits, secure card data handling, and accurate payment processing using Python exceptions, context managers, and type hints.

### Features Implemented

**1. R-04: No-Receipt Returns**
- Enforces a no-receipt return limit of ₹2,000 per mobile number per calendar day.
- Applies additional approval requirements for returns above ₹1,000.
- Helps prevent misuse of no-receipt return transactions.

**2. R-05: Offline Transaction Limit**
- Allows offline processing up to 5,000 transactions or 4 hours.
- Stops offline processing when either limit is reached, whichever comes first.
- Helps maintain transaction control during network outages.

**3. R-06: Money Representation**
- Stores and calculates all monetary amounts internally as integer paise.
- Displays amounts in rupees with two decimal places.
- Avoids floating-point precision errors in financial calculations.

**4. R-07: Card Data Security**
- Stores only the payment gateway token.
- Does not store actual card details.
- Helps protect sensitive customer payment information.

**5. R-08: Exact Tender Validation**
- A sale is completed only when the sum of all payment tenders exactly matches the grand total.
- Prevents underpayment and overpayment during transaction completion.

### Business Rules Summary

| Rule | Description |
|---|---|
| R-04 | No-receipt returns limited to ₹2,000 per mobile number per calendar day; additional approval applies above ₹1,000 per return |
| R-05 | Offline limit: 5,000 transactions or 4 hours, whichever comes first |
| R-06 | Store and calculate money in integer paise; display in rupees with two decimal places |
| R-07 | Store only the payment gateway token, not card data |
| R-08 | Complete a sale only when total tenders exactly equal the grand total |

### Python Concepts Applied
- Exception handling using `try`, `except`, and `raise`.
- Custom exceptions for business-rule violations.
- Context managers using the `with` statement.
- Type hints for readable and maintainable code.
- Integer-based monetary calculations.
- Validation of payment and transaction data.

### Project Objective
The objective is to apply Python exception handling, context managers, and type hints to real-world POS workflows while ensuring secure payment processing, accurate financial calculations, and reliable transaction validation.

### Conclusion
Completed the S1-T42 project task scope by focusing on return validation, offline transaction controls, secure card token handling, and exact payment validation as part of the RET-CP-02 POS application.