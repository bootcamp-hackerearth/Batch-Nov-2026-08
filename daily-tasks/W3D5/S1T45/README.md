# RET-CP-02 – POS & In-Store Transaction Management

## S1-T45 – Testing with pytest & Sprint 1 Project Completion

### Project Overview
This task focuses on testing the completed Sprint 1 features of the RET-CP-02 Point of Sale (POS) application using the pytest framework. The objective is to verify that all implemented functions work correctly and satisfy the defined business requirements before External Review #1.

### Testing Activities Completed

**1. Unit Testing**
- Wrote pytest unit tests for every function completed during Sprint 1.
- Verified individual functions and their expected outputs.
- Tested valid and invalid input scenarios.

**2. Business Rule Validation**
- Tested transaction voiding according to F-09.
- Verified discount limits under R-01 and R-02.
- Tested the 30-day return window under R-03.
- Validated no-receipt return restrictions under R-04.
- Tested offline transaction limits under R-05.
- Verified money calculations using integer paise under R-06.
- Checked secure gateway token handling under R-07.
- Validated exact tender and grand-total matching under R-08.

**3. Exception Testing**
- Tested custom exceptions using `pytest.raises()`.
- Verified that invalid operations raise the expected exceptions.
- Checked error handling for business-rule violations.

**4. Test Execution**
- Executed the test suite using pytest.
- Identified and fixed test failures.
- Verified that all completed sprint functions pass their unit tests.

### Testing Tools and Concepts
- Python pytest framework.
- Unit testing and assertions.
- Fixtures using `@pytest.fixture`.
- Parametrized testing using `@pytest.mark.parametrize`.
- Exception testing using `pytest.raises()`.
- Test execution and debugging.

### Commands Used

Install pytest:

```bash
python -m pip install pytest
```

Run all tests:

```bash
python -m pytest -v
```

Run tests with a coverage report (if pytest-cov is installed):

```bash
python -m pytest --cov
```

### Sprint 1 Completion Objective
The objective is to ensure that all completed Sprint 1 functions are tested, all test cases pass successfully, and the POS application is ready for External Review #1.

### Conclusion
Completed the S1-T45 testing task scope by preparing and executing pytest unit tests for the RET-CP-02 POS application, validating implemented business rules, checking exception handling, and preparing the Sprint 1 work for External Review #1.