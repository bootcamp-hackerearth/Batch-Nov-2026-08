# W1D4 – Loops & String Handling (S1-T10)

## 1. What Is It & Why Is It Used?
- **`for` Loops & `enumerate()`:** Iterate over collections (cart items, SKU records, offline sync batches) cleanly without index errors. `enumerate(items, start=1)` generates 1-based line numbers automatically.
- **`while` Loops:** Repeat actions until a condition is met (e.g., interactive till prompts, retry loops, or guessing games).
- **Nested Loops:** A loop inside another loop used for tabular grids, multi-line reports, or iterating across transactions and their line items.
- **String Cleaning & Slicing:** Methods like `.strip()`, `.upper()`, `.lower()`, `.title()`, and `.split()` sanitize user/scanner input, while slicing (`text[::-1]`) reverses strings cleanly.
- **f-Strings (`f"{val:>10.2f}"`):** Format aligned columns, currency values to 2 decimal places, and clean terminal receipts.

## 2. Practical Application in RET-CP-02 (POS & In-Store Transaction Management)
- **Iterating Cart Lines (`txn_line`):** Looping through each `TransactionLine` in a `Transaction` (`txn`) to calculate `subtotal`, `discount_total`, `tax_total`, and `grand_total` (`F-01`).
- **Input Cleaning & Receipt Printing:** Normalizing scanned SKUs (`sku_id.strip().upper()`) and store/till IDs (`"S001"`, `"T01"`), and using f-strings to print aligned customer receipts with exact 2-decimal INR figures (`R-06`).

## 3. Quick 5-Point Explanation
1. `for` loops process fixed sequences (like transaction lines), while `while` loops repeat until a condition changes.
2. `enumerate(lines, start=1)` assigns exact 1-based `line_no` values required by the `txn_line` table schema.
3. Nested loops handle two-dimensional structures such as multiplication tables or printing headers with multiple line items.
4. String methods (`strip()`, `upper()`, `title()`, `split()`) clean messy input before database storage or lookup.
5. f-strings with alignment and precision specifiers (`:<12`, `:>10.2f`) format readable receipts and price tables.

## 4. Doubts & Resolutions Discussed
- **Question:** *How should `line_no` be tracked when adding multiple items to a `Transaction`?*
  - **Resolution:** Per TDD Section 13, `line_no` starts at `1` (`len(self.lines) + 1` or `enumerate(..., start=1)`), ensuring sequential numbering per `txn_id`.
- **Question:** *Why normalize `sku_id`, `store_id`, and `till_id` strings?*
  - **Resolution:** Accidental spaces or lowercase input (`" sku-101 "`) would fail exact SKU/store lookups unless cleaned with `.strip().upper()`.
