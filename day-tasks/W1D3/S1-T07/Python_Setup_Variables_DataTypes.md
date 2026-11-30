# W1D3 – Python Setup, Variables & Data Types (S1-T07)

## 1. What Is It & Why Is It Used?
- **Python Environment Setup (Interpreter, `.venv`, VS Code, `.env`):** Isolates project dependencies (`pytest`, `python-dotenv`) so every pod member runs the exact same Python version and keeps sensitive keys/environment settings out of Git.
- **Variables & Dynamic Typing:** Named labels pointing to values in memory (`store_id = "S001"`). Using clear `snake_case` names and **type hints** (`int`, `str`, `float`, `bool`) prevents bugs in large retail applications.
- **Core Data Types:**
  - `int`: Whole numbers with arbitrary precision—used for quantities and **money in paise** (`118000` paise = ₹1,180.00).
  - `float`: Decimal numbers (`18.0`, `0.10`)—used for percentages, but avoided for exact currency math due to binary floating-point rounding errors.
  - `str`: Text data (`"SKU-1001"`, `"S001"`, `"T01"`).
  - `bool`: Logical flags (`True` / `False`)—e.g., `offline = True`.
  - `list`, `dict`, `tuple`: Collections for cart line items, SKU lookups, and configuration mappings.

## 2. Practical Application in RET-CP-02 (POS & In-Store Transaction Management)
- **Exact Money Rule (`R-06`):** In RET-CP-02, every money amount is stored and computed as an **`int` in paise** internally and formatted to 2 decimal places only at display/receipt time (`1180.00 INR` → `118000` paise).
- **Store Configuration (`TDD Section 19`):** Operational constants like `STORE_ID = "S001"` (`str`), `OFFLINE_MAX_TXNS = 5000` (`int`), and `LINE_DISCOUNT_LIMIT_PCT = 10` (`int`) rely on strict data types so validation checks (`qty >= 1`, `discount <= 10`) never fail from string-vs-number mismatches.

## 3. Quick 5-Point Summary
1. A clean Python environment uses a **virtual environment (`.venv`)** and **`.env`** file to separate dependencies and environment configuration from source code.
2. **Variables** store references to typed objects; Python is dynamically typed, and `type()` / `isinstance()` verify types at runtime.
3. **`int`** handles exact counts and paise currency values without floating-point rounding drift.
4. **`str`** and **`bool`** represent identifiers (`SKU`, `txn_id`, `STORE_ID`) and state flags (`offline`, `is_approved`).
5. Proper data types and centralized configuration (`config.py`) enforce RET-CP-02 business rules (`R-01` to `R-08`) reliably across till and central services.

## 4. Doubts & Resolutions Discussed
- **Question:** *Why does RET-CP-02 store money in integer paise instead of `float`?*
  - **Resolution:** Floating-point math (`0.1 + 0.2 = 0.30000000000000004`) causes penny/paisa discrepancies during end-of-day reconciliation (`F-08`). Integer paise guarantees exact arithmetic.
