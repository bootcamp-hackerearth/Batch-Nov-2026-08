# S1-T43 -- Testing with pytest & Sprint 1 Project Completion

## 1. Introduction to Software Testing

**Software testing** is the process of checking whether a program works
as expected. It helps identify bugs, verify requirements, and improve
software quality.

### Why testing is important

-   Finds errors before software is delivered.
-   Checks that functions produce the expected results.
-   Prevents existing features from breaking when code changes.
-   Improves reliability and maintainability.
-   Provides confidence when updating a project.

## 2. Introduction to pytest

**pytest** is a popular Python testing framework. It makes it easy to
write and run tests using simple Python functions and assertions.

### Install pytest

``` bash
python -m pip install pytest
```

### Check the installation

``` bash
python -m pytest --version
```

## 3. Writing Your First pytest Test

pytest normally discovers test files whose names start with `test_` or
end with `_test.py`. Test functions should start with `test_`.

### Example project structure

``` text
project/
├── calculator.py
└── test_calculator.py
```

### calculator.py

``` python
def add(a: int, b: int) -> int:
    return a + b

def subtract(a: int, b: int) -> int:
    return a - b
```

### test_calculator.py

``` python
from calculator import add, subtract

def test_add():
    assert add(2, 3) == 5

def test_subtract():
    assert subtract(5, 2) == 3
```

### Run the tests

``` bash
python -m pytest -v
```

**Expected result:** pytest reports that both tests passed.

## 4. The `assert` Statement

The `assert` statement checks whether an expression is true. If it is
false, the test fails.

``` python
def test_addition():
    result = 10 + 5
    assert result == 15
```

Common assertion patterns:

``` python
assert result == expected
assert result != unexpected
assert value is None
assert item in collection
assert isinstance(value, int)
```

A test should check meaningful expected behavior, not simply repeat the
implementation.

## 5. Common pytest Features

### Test multiple inputs with parametrization

`@pytest.mark.parametrize` runs the same test with multiple sets of
input values.

``` python
import pytest

@pytest.mark.parametrize(
    "a, b, expected",
    [
        (2, 3, 5),
        (10, 5, 15),
        (-1, 1, 0),
    ],
)
def test_add(a, b, expected):
    assert a + b == expected
```

### Check expected exceptions

Use `pytest.raises()` to verify that code raises the expected exception.

``` python
import pytest

def divide(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero.")
    return a / b

def test_divide_by_zero():
    with pytest.raises(ZeroDivisionError):
        divide(10, 0)
```

### Fixtures

A **fixture** provides reusable setup data or resources for tests.
Fixtures are created using `@pytest.fixture`.

``` python
import pytest

@pytest.fixture
def sample_numbers():
    return [10, 20, 30]

def test_total(sample_numbers):
    assert sum(sample_numbers) == 60
```

### Test discovery and execution

  Command                                 Purpose
  --------------------------------------- -----------------------------------
  `python -m pytest`                      Run discovered tests
  `python -m pytest -v`                   Show detailed test results
  `python -m pytest test_calculator.py`   Run one test file
  `python -m pytest -k add`               Run tests whose names match `add`
  `python -m pytest -x`                   Stop after the first failure
  `python -m pytest -q`                   Show concise output
  `python -m pytest --collect-only`       List tests without running them

## 6. Understanding pytest Results

  Result      Meaning
  ----------- -----------------------------------------------------------
  `PASSED`    The test succeeded
  `FAILED`    The test ran but an assertion or expected behavior failed
  `ERROR`     An error occurred during test setup or execution
  `SKIPPED`   The test was intentionally not run
  `XFAIL`     The test was expected to fail and did fail
  `XPASS`     A test marked as expected to fail passed unexpectedly

When a test fails, read the traceback, identify the failing assertion,
and fix the implementation or test expectation as appropriate.

## 7. Code Coverage

**Code coverage** measures how much of the source code is executed while
tests run. It helps identify code that may not be tested.

Install the coverage plugin:

``` bash
python -m pip install pytest-cov
```

Run tests with coverage:

``` bash
python -m pytest --cov
```

Generate a terminal report:

``` bash
python -m pytest --cov --cov-report=term-missing
```

The missing-lines report helps identify code that needs additional
tests. High coverage is useful, but it does not guarantee that the tests
are meaningful or that the software is bug-free.

## 8. Types of Testing

  -----------------------------------------------------------------------
  Testing Type                        Purpose
  ----------------------------------- -----------------------------------
  Unit testing                        Tests one function or small
                                      component independently

  Integration testing                 Checks whether multiple components
                                      work together

  Functional testing                  Checks whether software meets its
                                      requirements

  Regression testing                  Checks that existing functionality
                                      still works after changes

  Edge-case testing                   Tests boundary values and unusual
                                      inputs
  -----------------------------------------------------------------------

## 9. Sprint 1 Project Completion

A **Sprint** is a fixed period during which a team works toward
completing a selected set of tasks or goals.

Sprint 1 completion means reviewing the work planned for the sprint,
verifying that the required tasks are finished, testing the
implementation, and preparing the deliverables.

### Sprint completion checklist

-   Review the Sprint 1 goals and assigned user stories.
-   Check the status of each task in the backlog or project board.
-   Complete the required implementation.
-   Run the relevant pytest test suite.
-   Fix failing tests and verify the changes.
-   Check code quality and type-checking requirements where applicable.
-   Review project documentation and README instructions.
-   Verify that files are organized correctly.
-   Commit and push the completed work to the correct Git branch.
-   Create or update a pull request if required by the workflow.
-   Attach required screenshots or evidence.
-   Update task statuses and communicate any pending work.

## 10. Git Commands for Project Completion

Check the current branch and working tree:

``` bash
git status
git branch
```

Review changed files:

``` bash
git diff
```

Stage and commit completed work:

``` bash
git add .
git commit -m "Complete Sprint 1 tasks"
```

Push the current branch:

``` bash
git push origin <branch-name>
```

Replace `<branch-name>` with the actual branch name. Check the
repository instructions before committing or pushing, and do not commit
virtual environments, secrets, or generated files that should be
excluded.

## 11. Key Takeaways

-   pytest is a Python framework for automated testing.
-   Test files and test functions commonly use the `test_` naming
    convention.
-   `assert` checks whether actual results match expected results.
-   Parametrization tests multiple input combinations.
-   `pytest.raises()` verifies expected exceptions.
-   Fixtures provide reusable test setup.
-   pytest command-line options help select and debug tests.
-   pytest-cov measures code coverage and identifies untested lines.
-   Unit, integration, functional, regression, and edge-case tests serve
    different purposes.
-   Sprint completion includes implementation, testing, documentation,
    Git updates, and evidence of completed work.

## 12. Preparation for Sprint 1 Completion

Before marking Sprint 1 complete:

1.  Review all assigned user stories and acceptance criteria.
2.  Confirm that each required implementation is complete.
3.  Run the relevant pytest tests and review the results.
4.  Fix failures and add tests for important edge cases.
5.  Review coverage results if coverage is required.
6.  Check documentation, Git status, commits, and remote push.
7.  Submit the required deliverables and screenshots.
