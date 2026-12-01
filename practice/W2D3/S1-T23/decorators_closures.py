import time
from functools import wraps


# 1. Closure
def multiplier(n):

    def multiply(x):
        return x * n

    return multiply


# 2. Logging Decorator
def logging_decorator(func):

    @wraps(func)
    def wrapper(*args, **kwargs):
        print("Function started")

        result = func(*args, **kwargs)

        print("Function completed")

        return result

    return wrapper


# 3. Timed Decorator
def timed(func):

    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()

        result = func(*args, **kwargs)

        end = time.time()

        print("Time taken:", end - start)

        return result

    return wrapper


# 4. Retry Decorator
def retry(max_attempts):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)

                except Exception as e:
                    print("Attempt", attempt, "failed:", e)

            raise Exception("All attempts failed")

        return wrapper

    return decorator


# Sample function 1
@logging_decorator
def greet():
    print("Hello Python")


# Sample function 2
@timed
def calculate():
    time.sleep(1)
    print("Calculation completed")


# Sample function 3
count = 0

@retry(max_attempts=3)
def test():
    global count
    count += 1

    if count < 3:
        raise ValueError("Temporary error")

    print("Test successful")


# Main
double = multiplier(2)

print("Multiplier:", double(5))

greet()

calculate()

test()