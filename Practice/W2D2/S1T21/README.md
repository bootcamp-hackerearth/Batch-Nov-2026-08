RET-CP-02: POS & In-Store Transaction Management
Task: S1-T21 - Tender Validation (F-05)
Topic: W2D2 - Collections Module & Sorting

What Was Done:
1. Implemented the `validate_tenders` function (F-05) inside `pos/domain/tenders.py` as a pure function.
2. Used `sorted()` to order customer tenders by sequence number (`seq`) without modifying the original input list.
3. Used `collections.defaultdict(int)` to group payment amounts by method and track gift card usage.
4. Added validation checks for supported payment methods (`cash`, `card`, `upi`, `gift_card`), positive amounts, required digital payment references, gift card balances, short payments, and non-cash overpayments.
5. Calculated `sum_tenders`, `cash_due`, and `change` accurately in minor currency units (paise).
6. Added unit tests in `pos/tests/unit/test_tenders.py` and verified all test cases pass.

How to Run Tests:
pytest pos/tests/unit/test_tenders.py

