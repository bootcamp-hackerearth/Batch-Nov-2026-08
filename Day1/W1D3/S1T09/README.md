# W1D3 – S1-T09: POS Configuration

## Objective
To create a configuration module for the POS system using Python.

## Implementation
- Created config.py to store POS configuration settings.
- Added store and till identification settings.
- Added offline transaction and time limits.
- Added line-level and total discount limits.
- Added the daily limit for returns without receipts.
- Used environment variables with default values.
- Created .env.example to document the configuration variables.

## Testing
Created unit tests to verify:
- Default configuration values.
- Correct data types of configuration settings.

## Test Results
- Total tests: 2
- Passed: 2
- Failed: 0

## Files Created
- pos/config.py
- pos/tests/unit/test_config.py
- pos/tests/unit/__init__.py
- pos/till/__init__.py
- pos/__init__.py
- .env.example

## Pending Work
- Review configuration defaults against TDD Section 19.
- Complete any additional assigned POS features.

## Conclusion
Successfully created and tested the POS configuration module.
