# S1-T22 – Decorators & Closures

## Objective
To understand Python Decorators and Closures and learn how they are used in real-world applications.

## 1. Decorators
A decorator is a function that adds extra functionality to another function without modifying its original code.

Uses:
- Logging
- Authentication
- Validation
- Measuring execution time

# Example
def my_decorator(func):
    def wrapper():
        print("Before function")
        func()
        print("After function")
    return wrapper


@my_decorator
def greet():
    print("Hello Gokul")


greet()

output - 
    Before function
    Hello Gokul
    After function


## 2. Closures
A closure is an inner function that remembers variables from its outer function even after the outer function has finished executing.

Uses:
- Remembering values
- Maintaining state
- Creating reusable functions

# Example 
def outer():
    message = "Hello"

    def inner():
        print(message)

    return inner


result = outer()
result()

output - Hello

## 3. Difference
- Decorators add extra functionality to existing functions.
- Closures remember variables from outer functions.

## 4. RET-CP-02 Application
In the POS application, decorators can be used to log payment validation activities, while closures can remember configuration values or maintain function state.

## Conclusion
Decorators and Closures help make Python programs reusable, organized and easier to maintain.