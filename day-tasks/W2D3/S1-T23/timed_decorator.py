
import time
from functools import wraps


def timed(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.perf_counter()

        result = func(*args, **kwargs)

        end_time = time.perf_counter()
        execution_time = end_time - start_time

        print(
            f"{func.__name__} executed in "
            f"{execution_time:.4f} seconds"
        )

        return result

    return wrapper


@timed
def calculate_sum():
    total = sum(range(1_000_001))
    return total


result = calculate_sum()

print("Sum:", result)
