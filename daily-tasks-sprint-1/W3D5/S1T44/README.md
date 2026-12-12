# S1-T44 – Testing with pytest & Sprint 1 Project Completion

## Project Overview
This project demonstrates Python testing using pytest. It includes a calculator CLI, bank account operations, custom exceptions, and automated test cases.

## Features
- Calculator operations: addition, subtraction, multiplication, and division.
- CLI input and output testing.
- Reusable pytest fixtures.
- Parametrized tests for multiple test cases.
- Custom exception handling for invalid amounts and insufficient funds.
- Exception testing using `pytest.raises`.

## Project Structure
```text
S1T44/
├── calculator.py
├── bank.py
├── cli.py
├── test_cli.py
├── test_bank.py
└── README.md
```

## Installation
```bash
python -m pip install pytest
```

## Run the Application
```bash
python cli.py
```

## Run Tests
```bash
python -m pytest -v
```

## Testing Concepts Used
- Fixtures
- Parametrized testing
- Monkeypatch
- Output capture using capsys
- Exception testing using pytest.raises

## Conclusion
Completed a Python CLI testing exercise using pytest, tested custom exceptions, and documented the project for Sprint 1 completion.
