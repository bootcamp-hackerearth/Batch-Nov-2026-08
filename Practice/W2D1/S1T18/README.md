RET-CP-02 – Project Task (S1-T18)
Topic: Lists, Tuples, Sets & Dictionaries
Sprint / Day: Sprint 1 – W2D1

Objective:
Implement the ReturnLine data model in pos/domain/models.py and the pure Transaction totals (F-01, F-02) calculation algorithm in pos/domain/totals.py following TDD Section 15.

What Was Implemented:

1. ReturnLine Model (pos/domain/models.py)
Represents quantities returned per transaction line (return_line table):
- return_id (str): Unique return identifier
- original_txn_id (str): Original sale transaction ID
- line_no (int): Line number from the original transaction
- qty_returned (int): Number of units returned
- refund_amount (int): Refund amount in paise
- created_at (datetime): Return timestamp

2. Transaction Totals Algorithm (pos/domain/totals.py)
Implemented pure functions (calculate_line_totals and calculate_transaction_totals) using integer paise (R-06):
- Validates allowed GST rates using a set ({5, 12, 18, 28}) and detects duplicate line_no entries.
- Computes line gross, discount, line_total, and tax_component per TDD Section 15 (Algorithm 1).
- Aggregates transaction subtotal, discount_total, tax_total, and grand_total into a dict with an immutable tuple of line summaries.

Verification & Testing:
- Added unit tests in pos/tests/unit/test_totals.py covering ReturnLine instantiation and test case T-01 (qty=2, unit_price=1180.00, discount=10%, tax=18% -> grand_total=2124.00, tax_total=324.00).
- Verified all tests pass using python -m pytest pos/tests/unit/test_totals.py -v.


