# W1D3 – S1-T08: Python Setup, Variables & Data Types (Guided Hands-on Lab)

## Objective
To build and test standalone Python exercises practicing variables, data types, arithmetic operations, exception handling, and conditional logic (`if / elif / else`).

## Implementation
- Verified local Python installation, VS Code Python extension, and interactive REPL `type()` checks.
- Created `calculator.py` supporting four basic operations (`+`, `-`, `*`, `/`) with `ZeroDivisionError` and invalid operator handling.
- Created `grade_classifier.py` using `if / elif / else` statements to map numeric scores (`0–100`) to letter grades (`A–F`) with boundary validation.
- Wrote automated unit tests in `test_w1d4_guided.py` (or `test_w1d3_guided.py`) covering normal inputs and edge cases.

## Testing
Created unit tests to verify:
- All four arithmetic operations (`+`, `-`, `*`, `/`).
- Division-by-zero exception handling (`ZeroDivisionError`).
- Grade classification across all score brackets (`A` through `F`) and invalid score rejection (`ValueError`).

## Test Results
- Total tests: 2
- Passed: 2
- Failed: 0

## Files Created
- day-tasks/W1D3/S1-T08/calculator.py
- day-tasks/W1D3/S1-T08/grade_classifier.py
- day-tasks/W1D3/S1-T08/test_w1d3_guided.py
- day-tasks/W1D3/S1-T08/README.md

## Pending Work
- Move on to implementing the RET-CP-02 configuration module (`S1-T09`).

## Conclusion
Successfully built, executed, and verified the guided Python calculator and grade classifier exercises.