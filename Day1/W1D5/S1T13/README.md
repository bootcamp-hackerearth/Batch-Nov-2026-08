# Functions, Scope & Comprehensions

# 1. Functions
A function is a reusable block of code that performs a specific task.

Why do we use functions?
- Avoid repeating code.
- Reuse code whenever needed.
- Make programs easier to understand.
- Make debugging and testing easier.
Important terms:
- def – defines a function.
- Parameter – variable mentioned in function definition.
- Argument – value passed when calling a function.
- return – sends a result back from a function.
- Function call – executes a function.

# 2. Types of Functions
1. Built-in functions – already available in Python, such as print(), len(), sum().
2. User-defined functions – functions created by developers using def.
3. Lambda functions – small anonymous functions created using lambda.
4. Recursive functions – functions that call themselves.

# 3. Function Arguments
Arguments allow us to pass information into functions.
- Positional arguments: Values are passed according to their position.
- Keyword arguments: Values are passed using parameter names.
- Default arguments: Parameters have predefined values.
- Variable-length arguments: Allow a function to accept multiple arguments using *args and **kwargs.

# 4. Scope in Python
Scope defines where a variable can be accessed in a program.

Types of scope (LEGB rule):
Scope	Meaning
Local	Variable created inside a function
Enclosing	Variable in an outer function
Global	Variable created at the module level
Built-in	Python's predefined names like print() and len()

Important keywords:
- global – allows modification of a global variable inside a function.
- nonlocal – allows modification of a variable in an enclosing function.

# 5. List Comprehension
List comprehension is a short and readable way to create a new list from an existing iterable.

Main parts:
- Expression – value to be added.
- Iteration – loops through elements.
- Condition – optional filtering condition.
Why use it?
- Reduces multiple lines of code.
- Makes list creation simpler.
- Useful for filtering and transforming data.

# 6. Dictionary Comprehension
Dictionary comprehension creates dictionaries in a single expression.

It uses:
- Key expression.
- Value expression.
- Iteration.
- Optional condition.
It is useful for creating key-value pairs from existing data.

# 7. Set Comprehension
Set comprehension creates a set using an iterable.

Why use it?
- Creates unique values.
- Removes duplicates automatically.
- Useful when duplicate data is not required.

# 8. Generator Expressions
Generator expressions produce values one at a time instead of creating an entire list in memory.

Why use them?
- Save memory.
- Useful for processing large amounts of data.
- Values are generated when needed.