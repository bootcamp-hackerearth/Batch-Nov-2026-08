# S1-T40 -- Exceptions, Context Managers & Type Hints

## 1. Python Exceptions

An **exception** is an error that occurs while a Python program is
running. Exception handling allows a program to respond to errors
instead of stopping unexpectedly.

### Exception-handling keywords

  Keyword     Purpose
  ----------- --------------------------------------------------
  `try`       Contains code that may cause an exception
  `except`    Handles a specific exception
  `else`      Runs when no exception occurs in the `try` block
  `finally`   Runs whether an exception occurs or not
  `raise`     Manually raises an exception

### Example

``` python
try:
    num1 = int(input("Enter first number: "))
    num2 = int(input("Enter second number: "))
    result = num1 / num2
except ValueError:
    print("Please enter valid numbers.")
except ZeroDivisionError:
    print("Cannot divide by zero.")
else:
    print("Result:", result)
finally:
    print("Program execution completed.")
```

### Common built-in exceptions

  Exception             Meaning
  --------------------- -------------------------------------------------
  `ValueError`          A value has the correct type but is invalid
  `TypeError`           An operation is used with an inappropriate type
  `ZeroDivisionError`   A number is divided by zero
  `FileNotFoundError`   A requested file does not exist
  `KeyError`            A dictionary key is not found
  `IndexError`          A sequence index is out of range

## 2. Custom Exceptions

Python allows developers to define application-specific exceptions by
creating classes that inherit from the built-in `Exception` class.

### Example

``` python
class InsufficientFundsError(Exception):
    pass

class InvalidAmountError(Exception):
    pass
```

Custom exceptions represent specific application errors clearly and make
error handling easier to understand.

### Raising and handling a custom exception

``` python
class InvalidAmountError(Exception):
    pass

def deposit(amount: float) -> None:
    if amount <= 0:
        raise InvalidAmountError("Amount must be greater than zero.")
    print("Deposit successful.")

try:
    deposit(-100)
except InvalidAmountError as error:
    print("Transaction failed:", error)
```

## 3. Context Managers

A **context manager** manages resources such as files and ensures they
are properly cleaned up after use. Python commonly uses the `with`
statement to work with context managers.

### Writing to a file

``` python
with open("sample.txt", "w", encoding="utf-8") as file:
    file.write("Hello Python")
```

### Reading from a file

``` python
with open("sample.txt", "r", encoding="utf-8") as file:
    content = file.read()
    print(content)
```

**Advantages:** - Automatically closes the file after the `with`
block. - Helps prevent resource leaks. - Keeps file-handling code clean
and readable. - Ensures cleanup even if an exception occurs inside the
block.

A context manager can also be implemented using `__enter__()` and
`__exit__()` methods or the `contextlib` module.

## 4. JSON File Handling

**JSON (JavaScript Object Notation)** is a lightweight text format used
to store and exchange structured data. Python provides the built-in
`json` module.

  Method           Purpose
  ---------------- -----------------------------------------
  `json.dump()`    Writes Python data to a JSON file
  `json.load()`    Reads JSON data from a file
  `json.dumps()`   Converts Python data into a JSON string
  `json.loads()`   Converts a JSON string into Python data

### Writing JSON data

``` python
import json

data = {"name": "John", "age": 25}

with open("data.json", "w", encoding="utf-8") as file:
    json.dump(data, file, indent=4)
```

### Reading JSON data

``` python
import json

with open("data.json", "r", encoding="utf-8") as file:
    data = json.load(file)

print(data["name"])
print(data["age"])
```

Using `with open()` ensures that the file is closed automatically.

## 5. Python Type Hints

**Type hints** specify the expected data types of variables, function
parameters, and return values. They improve code readability and help
static type-checking tools identify possible type errors. Python does
not enforce type hints automatically at runtime.

### Example

``` python
def add(a: int, b: int) -> int:
    return a + b

result: int = add(10, 20)
print(result)
```

**Output:**

``` text
30
```

### Common type hints

  Type Hint           Meaning
  ------------------- ------------------------------------------------
  `int`               Integer
  `float`             Floating-point number
  `str`               String
  `bool`              Boolean
  `list[int]`         List of integers
  `dict[str, int]`    Dictionary with string keys and integer values
  `tuple[str, int]`   Tuple containing a string and an integer
  `None`              No return value

### Optional values

Use `str | None` when a value can be either a string or `None`.

``` python
def find_name(user_id: int) -> str | None:
    if user_id == 1:
        return "John"
    return None
```

## 6. Mypy -- Static Type Checker

**Mypy** is a static type checker for Python. It checks type hints and
reports possible type errors without executing the program.

### Install Mypy

``` bash
python -m pip install mypy
```

### Check one file

``` bash
python -m mypy calculator.py
```

### Check multiple files

``` bash
python -m mypy calculator.py bank.py cli_json.py
```

### Example of a type error

``` python
def add(a: int, b: int) -> int:
    return a + b

result: int = add("10", 20)
```

Mypy can report that a string was passed where an integer was expected.

**Benefits:** - Detects potential type errors early. - Improves code
reliability. - Makes function inputs and outputs clearer. - Supports
easier maintenance of larger projects.

## 7. Key Takeaways

-   Exceptions help handle runtime errors safely.
-   `try`, `except`, `else`, and `finally` control exception handling.
-   `raise` is used to raise exceptions manually.
-   Custom exceptions represent application-specific errors.
-   Context managers use `with` to manage resources and clean them up
    automatically.
-   The `json` module supports reading and writing structured JSON data.
-   Type hints describe expected parameter and return types.
-   Mypy checks type hints and reports possible type errors without
    running the program.

## 8. Preparation for Hands-on Work (S1-T41)

The following concepts will be applied in the hands-on exercises:

1.  Add input validation to a calculator using `try`, `except`, `else`,
    and `finally`.
2.  Create and use `InsufficientFundsError` and `InvalidAmountError`.
3.  Store command-line data in a JSON file using `with`.
4.  Add type hints and resolve Mypy findings.
