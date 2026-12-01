
import time
from functools import wraps


# Closure: creates a multiplier function
def multiplier(number):
    def multiply(value):
        return number * value

    return multiply


# Logging decorator
def logging_decorator(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"Starting: {func.__name__}")
        result = func(*args, **kwargs)
        print(f"Finished: {func.__name__}")
        return result

    return wrapper


# Timed decorator
def timed(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()

        print(f"Execution time: {end - start:.4f} seconds")
        return result

    return wrapper


# Retry decorator
def retry(max_attempts):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    print(f"Attempt {attempt}")
                    return func(*args, **kwargs)
                except Exception:
                    if attempt == max_attempts:
                        raise
                    print("Retrying...")

        return wrapper

    return decorator


# Test closure
double = multiplier(2)
print("Closure result:", double(10))


# Test all three decorators together
attempt_count = [0]


@logging_decorator
@timed
@retry(max_attempts=3)
def process_transaction():
    attempt_count[0] += 1

    if attempt_count[0] < 3:
        raise ConnectionError("Temporary connection error")

    return "Transaction processed successfully!"


try:
    result = process_transaction()
    print("Result:", result)
except ConnectionError:
    print("Transaction failed after retries.")
