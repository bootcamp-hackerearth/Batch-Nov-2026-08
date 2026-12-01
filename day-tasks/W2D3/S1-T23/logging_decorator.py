
from functools import wraps


def logging_decorator(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Starting function: {func.__name__}")

        result = func(*args, **kwargs)

        print(f"Finished function: {func.__name__}")
        return result

    return wrapper


@logging_decorator
def add_numbers(a, b):
    return a + b


@logging_decorator
def greet(name):
    return f"Hello, {name}!"


print("Addition result:", add_numbers(10, 20))
print("Greeting:", greet("Developer"))
