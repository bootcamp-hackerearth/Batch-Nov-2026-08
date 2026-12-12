# RET-CP-02 – POS & In-Store Transaction Management

## S1-T39 – Generators & Requests Library

### Project Overview
This project focuses on developing a Point of Sale (POS) system for managing in-store retail transactions. As part of S1-T39, the project covers transaction voiding and the enforcement of important retail business rules.

### Features Implemented

**1. F-09: Void Transaction**
- Allows a manager to void a completed transaction.
- A transaction can be voided only on the same business day.
- Prevents voiding transactions outside the permitted business day.

**2. R-01: Line Discount Limit**
- Allows a line-item discount of up to 10% without approval.
- Discounts exceeding 10% require approval.

**3. R-02: Total Discount Limit**
- Allows a total transaction discount of up to 15% of the subtotal without approval.
- Discounts exceeding the limit require approval.

**4. R-03: Return Window**
- Allows returns within 30 days from the sale's business date.
- Prevents returns after the permitted 30-day period.

### Business Rules Summary

| Rule | Description |
|---|---|
| F-09 | Completed transactions can be voided by a manager on the same business day |
| R-01 | Line discount limit without approval: 10% |
| R-02 | Total discount limit without approval: 15% of subtotal |
| R-03 | Return window: 30 days from sale business date |

### Learning Concepts Applied
- Python generators and the `yield` keyword.
- Memory-efficient iteration using generators.
- Reading and processing data efficiently.
- Using the Python `requests` library to communicate with APIs.
- Exception handling for reliable application behavior.
- Applying business rules in a practical retail application.

### Project Objective
The objective of this task is to apply Python concepts to a realistic POS application while enforcing transaction controls, discount restrictions, and return policies.

### Conclusion
Completed the S1-T39 project task scope by focusing on transaction void functionality and retail business-rule enforcement, connecting the day's Python learning concepts with the RET-CP-02 POS project.