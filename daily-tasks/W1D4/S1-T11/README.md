# W1D4 – S1-T11: Loops & String Handling (Guided Hands-on Lab)

## Objective
To build and verify four standalone Python exercises practicing nested loops, `while` loops with attempt counters, string manipulation utilities, and f-string tabular formatting.

## Implementation
- Created `loops_and_strings.py` containing four guided exercises:
  - Multiplication table generator using nested `for` loops.
  - Number-guessing game with attempt counting and feedback prompts.
  - String utility functions: alphanumeric palindrome checker (`is_palindrome`), word counter (`count_words`), and title-case formatter (`to_title_case`).
  - Formatted SKU price table generator using f-string column alignment and 2-decimal precision.
- Wrote automated unit tests in `test_w1d4_guided.py` verifying all exercises.

## Testing
Created unit tests to verify:
- Attempt counting logic in the number-guessing game.
- Palindrome detection (including case and spacing normalization), word counting, and title-case formatting.
- Accurate SKU, product name, and 2-decimal price formatting in the f-string price table.

## Test Results
- Total tests: 3
- Passed: 3
- Failed: 0

## Files Created
- day-tasks/W1D4/S1-T11/loops_and_strings.py
- day-tasks/W1D4/S1-T11/test_w1d4_guided.py
- day-tasks/W1D4/S1-T11/README.md

## Pending Work
- Apply loops and string formatting to model the RET-CP-02 `txn` and `txn_line` tables (`S1-T12`).

## Conclusion
Successfully built, executed, and verified all four guided loop and string handling exercises.