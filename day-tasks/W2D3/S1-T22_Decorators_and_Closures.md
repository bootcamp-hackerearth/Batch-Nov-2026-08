
# W2D3 – Decorators & Closures

## S1-T22 – Foundation / Learning Task

## 1. Introduction

Decorators and Closures are Python concepts used to create reusable and flexible functions.

- **Closures:** Allow an inner function to remember variables from its outer function.
- **Decorators:** Allow us to add extra functionality to an existing function without modifying its original code.

## 2. Closures

### What is a Closure?

A closure is an inner function that remembers variables from its outer function even after the outer function has finished executing.

### Example

```python
def multiplier(number):
    def multiply(value):
        return value * number

    return multiply


double = multiplier(2)
triple = multiplier(3)

print(double(5))  # 10
print(triple(5))  # 15
```

### Explanation

- `multiplier()` is the outer function.
- `multiply()` is the inner function.
- The inner function remembers the value of `number`.
- `double` remembers 2, and `triple` remembers 3.

### Why are Closures Used?

- To remember values between function calls.
- To avoid using global variables.
- To create reusable functions with customized behavior.
- To maintain state inside a function.

## 3. Decorators

### What is a Decorator?

A decorator is a function that adds extra functionality to another function without changing its original code.

### Example

```python
def my_decorator(func):
    def wrapper():
        print("Before function execution")
        func()
        print("After function execution")

    return wrapper


@my_decorator
def greet():
    print("Hello!")


greet()
```

### Output

```text
Before function execution
Hello!
After function execution
```

### Explanation

- `my_decorator()` accepts another function.
- `wrapper()` adds extra functionality.
- `func()` executes the original function.
- `@my_decorator` applies the decorator to `greet()`.

### Why are Decorators Used?

- To reuse common functionality.
- To add logging.
- To measure execution time.
- To retry failed operations.
- To avoid repeating code in multiple functions.

## 4. Important Terms

| Term | Meaning |
|---|---|
| Closure | Inner function remembers outer variables |
| Decorator | Adds functionality to another function |
| Wrapper | Function that surrounds the original function |
| `@` syntax | Applies a decorator |
| `*args` | Accepts multiple positional arguments |
| `**kwargs` | Accepts multiple keyword arguments |
| `functools.wraps` | Preserves the original function's metadata |

## 5. Types of Decorators Used in Practice

### 5.1 Logging Decorator

A logging decorator displays or records information when a function is executed.

### 5.2 Timed Decorator

A timed decorator measures how long a function takes to execute.

### 5.3 Retry Decorator

A retry decorator executes a function again when it fails, up to a specified number of attempts.

### 5.4 Decorator with Arguments

A decorator can accept configuration values.

Example:

```python
@retry(max_attempts=3)
```

Here, the decorator is configured to allow a maximum of three attempts.

## 6. Application in RET-CP-02

Decorators and closures can support common POS application operations.

| Concept | Possible POS Application |
|---|---|
| Closure | Create reusable functions with configured values |
| Logging decorator | Log transaction or synchronization activity |
| Timed decorator | Measure transaction-processing execution time |
| Retry decorator | Retry operations that may temporarily fail |

These are possible applications of the concepts. The actual implementation will follow the requirements of the project task.

## 7. Key Differences

| Closures | Decorators |
|---|---|
| Remember variables from an outer function | Add functionality to another function |
| Use nested functions | Usually use a wrapper function |
| Help maintain state | Help extend function behavior |
| Can be used inside decorators | Can use closures internally |

## 8. Quick Revision

1. A closure remembers variables from its outer function.
2. A decorator adds functionality without changing the original function.
3. A wrapper executes additional logic around a function.
4. `@decorator` is the shortcut syntax for applying decorators.
5. `functools.wraps` preserves the original function's metadata.
6. `*args` and `**kwargs` help wrappers accept different arguments.

## 9. Conclusion

Decorators and closures help developers write reusable, maintainable, and flexible Python code.

In RET-CP-02, these concepts can be applied to logging, execution-time measurement, and retrying operations such as synchronization.

## 10. Learning Outcome

After studying this topic, I can:

- Explain closures and decorators.
- Create a closure using nested functions.
- Apply a decorator using `@` syntax.
- Understand logging, timing, and retry decorators.
- Identify where these concepts can be useful in the RET-CP-02 project.
