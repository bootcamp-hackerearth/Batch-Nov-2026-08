# W3D4 – Exceptions, Context Managers & Type Hints

## 1. Exceptions

**What is it?**

Exceptions are errors that occur while a program is running.

**Why is it used?**

- Prevents unexpected program crashes.
- Helps handle errors.
- Makes programs more reliable.

**Important keywords:** try, except, else, finally, raise.

**RET-CP-02 application:**

Used to handle invalid payment amounts, transaction errors and invalid inputs.

## 2. Context Managers

**What is it?**

A context manager manages resources automatically using the `with` statement.

**Why is it used?**

- Automatically closes files.
- Manages resources safely.
- Keeps code clean.

**Important terms:** with, open(), __enter__(), __exit__().

**RET-CP-02 application:**

Used when reading or writing POS transaction files and managing resources.

## 3. Type Hints

**What is it?**

Type hints specify the expected data types of variables, function parameters and return values.

**Why is it used?**

- Improves code readability.
- Helps developers understand functions.
- Makes code easier to maintain.

**Important types:** int, str, float, bool, list, dict.


## Conclusion

Exceptions help handle errors, context managers help manage resources safely, and type hints make code easier to understand. These concepts help us write reliable and maintainable Python code for the RET-CP-02 POS system.