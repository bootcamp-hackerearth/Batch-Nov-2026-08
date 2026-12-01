# Python Setup, Variables & Data Types 

# 1. Python Setup
Python setup means preparing the computer to write and execute Python programs.
- Python Interpreter: Executes Python code.
- VS Code: Used to write and edit Python programs.
- Python Extension: Provides Python support in VS Code.
- Virtual Environment (.venv): Creates a separate environment for project dependencies.
- .env file: Stores environment settings and sensitive information separately from source code.
- .gitignore: Prevents files such as .env and .venv from being uploaded to GitHub.

# 2. Variables
Variables are names used to store values in a program.
- Python uses dynamic typing, so we don't need to declare a variable's data type.
- Variable names should be meaningful and easy to understand.
- Use snake_case for variable names.
- Use uppercase letters for constants.
- Type hints help indicate the expected data type of a variable.
- The type() function checks the data type of a value.

# 3. Python Data Types
Data types define what kind of values a variable can store.
- int: Stores whole numbers.
- float: Stores decimal numbers.
- str: Stores text or characters.
- bool: Stores either True or False.
- None: Represents the absence of a value.
- list: Stores multiple items in an ordered collection.
- tuple: Stores multiple items in an ordered, unchangeable collection.
- dict: Stores data in key-value pairs.

# 4. Type Conversion
Type conversion means changing a value from one data type to another.
Python provides built-in functions such as:
- int() – converts a value into an integer.
- float() – converts a value into a decimal number.
- str() – converts a value into a string.
- bool() – converts a value into a Boolean.

# 5. Conditional Statements
Conditional statements are used to make decisions in a program.
- if checks a condition.
- elif checks another condition if the previous condition is false.
- else executes when none of the previous conditions are true.
Python uses indentation to define blocks of code.

# 6. Environment Variables and Secrets
- Environment variables store configuration values separately from source code.
- .env files are commonly used to store sensitive information.
- Passwords, database URLs and API keys should not be hardcoded.
- Sensitive files should be excluded using .gitignore.
- os.getenv() is used to read environment variables.