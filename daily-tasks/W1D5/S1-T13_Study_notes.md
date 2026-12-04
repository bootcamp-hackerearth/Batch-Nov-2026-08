
# S1-T13 – Functions, Scope & Comprehensions

## 1. Introduction

Functions, scope and comprehensions are important Python concepts.

They help us write reusable, organized, readable and efficient code.

## 2. Functions

### What is a function?

A function is a reusable block of code that performs a specific task.

### Why do we use functions?

- To avoid repeating code.
- To make programs easier to understand.
- To divide large programs into smaller tasks.
- To make code reusable and maintainable.

### Function syntax

```python
def function_name(parameters):
    """Function description."""
    return result
```

### Example

```python
def add(a, b):
    """Add two numbers and return the result."""
    return a + b

result = add(10, 20)
print(result)
```

Output:
```text
30
```

### Parameters and Arguments

- Parameters are variables mentioned in the function definition.
- Arguments are actual values passed when calling the function.

Example:

```python
def greet(name):  # name is a parameter
    print("Hello", name)

greet("John")  # John is an argument
```

### Return Statement

The return statement sends a result back from a function.

Example:

```python
def square(number):
    return number * number

print(square(5))
```

Output:
```text
25
```

### Docstrings

A docstring describes the purpose of a function, class or module.

Example:

```python
def multiply(a, b):
    """Multiply two numbers."""
    return a * b
```

## 3. Scope in Python

Scope defines where a variable can be accessed in a program.

### Local Scope

A variable created inside a function is called a local variable.

```python
def display():
    message = "Hello Python"
    print(message)

display()
```

### Global Scope

A variable created outside a function is called a global variable.

```python
count = 10

def display():
    print(count)

display()
```

### Global Keyword

The global keyword allows a function to modify a global variable.

```python
count = 10

def update():
    global count
    count += 5

update()
print(count)
```

Output:
```text
15
```

### Nonlocal Keyword

The nonlocal keyword allows an inner function to modify a variable belonging to its enclosing function.

```python
def outer():
    count = 0

    def inner():
        nonlocal count
        count += 1

    inner()
    print(count)

outer()
```

Output:
```text
1
```

## 4. Comprehensions

Comprehensions provide a shorter way to create lists, sets and dictionaries.

### List Comprehension

Used to create a new list in a single line.

```python
squares = [x * x for x in range(1, 6)]
print(squares)
```

Output:
```text
[1, 4, 9, 16, 25]
```

### List Comprehension with Condition

```python
even_numbers = [x for x in range(1, 11) if x % 2 == 0]
print(even_numbers)
```

Output:
```text
[2, 4, 6, 8, 10]
```

### Set Comprehension

Used to create a set containing unique values.

```python
numbers = [1, 2, 2, 3, 3]
unique_numbers = {x for x in numbers}

print(unique_numbers)
```

Output:
```text
{1, 2, 3}
```

### Dictionary Comprehension

Used to create dictionaries in a short way.

```python
squares = {x: x * x for x in range(1, 4)}
print(squares)
```

Output:
```text
{1: 1, 2: 4, 3: 9}
```

### Generator Expression

A generator expression produces values one at a time instead of creating the complete collection immediately.

```python
numbers = (x * 2 for x in range(1, 6))

for number in numbers:
    print(number)
```

## 5. Applications in RET-CP-08 POS Project

These concepts can be used in our Point of Sale application.

| Concept | POS Application |
|---|---|
| Functions | Calculate transaction totals and discounts |
| Parameters | Pass product price and quantity |
| Return | Return calculated totals |
| Docstrings | Explain the purpose of calculation functions |
| Local Scope | Store temporary transaction calculations |
| Global Scope | Understand shared configuration values |
| Nonlocal Scope | Manage variables inside nested functions |
| List Comprehension | Filter transaction items |
| Set Comprehension | Get unique product IDs |
| Dictionary Comprehension | Create product summaries |
| Generator Expression | Process transaction records efficiently |

## 6. Key Learning Points

1. Functions help us reuse code and reduce repetition.
2. Parameters receive input values, and return statements send results back.
3. Local variables belong to a function, while global variables are defined outside functions.
4. The global keyword modifies global variables, and nonlocal modifies variables in enclosing functions.
5. Comprehensions provide a concise way to create lists, sets and dictionaries.

## 7. Doubts and Clarifications

- Difference between parameters and arguments: Parameters are defined in a function, while arguments are passed during a function call.
- Difference between global and nonlocal: Global refers to the module-level variable, while nonlocal refers to a variable in an enclosing function.
- Difference between list and generator expressions: A list comprehension creates a complete list, while a generator produces values one at a time.

## 8. Conclusion

Functions, scope and comprehensions help developers write clean, reusable and efficient Python programs.

These concepts will help in implementing transaction calculations, discount processing, product filtering and payment-related operations in the RET-CP-08 POS project.
