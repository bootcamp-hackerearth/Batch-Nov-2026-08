# W1D4 – S1-T10: Loops & String Handling (Foundation Notes)

## Objective
To understand Python loops (`for`, `while`, nested loops) and string handling methods (`strip()`, `upper()`, `title()`, slicing, f-strings) in simple steps and document how they apply to the RET-CP-02 POS system.

## Implementation
- Reviewed `for` loops, `while` loops, nested loops, and `enumerate(items, start=1)` for 1-based line numbering.
- Documented string sanitization and formatting techniques (`.strip()`, `.upper()`, `.lower()`, `.title()`, `.split()`, slicing `[::-1]`, and f-string alignment/currency formatting).
- Connected loops and string handling to RET-CP-02 workflows, including aggregating `txn_line` totals (`F-01`), normalizing scanned `sku_id`/`store_id` strings, and formatting aligned customer receipts (`R-06`).
- Summarized key concepts in 5 concise points and logged doubts with resolutions.

## Testing
Reviewed markdown structure and verified alignment against:
- RET-CP-02 Technical Design Document (`TDD Section 13` 1-based `line_no` rule).
- RET-CP-02 Business Requirements Document (`R-06` 2-decimal currency display).

## Test Results
- Documentation review: Complete
- Doubts logged and resolved: 100%

## Files Created
- day-tasks/W1D4/S1-T10/Loops_And_Strings.md
- day-tasks/W1D4/S1-T10/README.md

## Pending Work
- Apply loop and string concepts in the guided hands-on lab (`S1-T11`) and RET-CP-02 transaction data models (`S1-T12`).

## Conclusion
Successfully documented Python loops and string handling concepts with practical RET-CP-02 examples.