
from functools import wraps


def retry(max_attempts):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    print(f"Attempt {attempt}")
                    return func(*args, **kwargs)

                except Exception as error:
                    print(f"Error: {error}")

                    if attempt == max_attempts:
                        print("Maximum attempts reached.")
                        raise

        return wrapper

    return decorator


# Sample function that fails twice and succeeds on the third attempt
attempt_count = 0


@retry(max_attempts=3)
def connect_to_server():
    global attempt_count
    attempt_count += 1

    if attempt_count < 3:
        raise ConnectionError("Server is temporarily unavailable")

    return "Connected successfully!"


try:
    result = connect_to_server()
    print(result)
except ConnectionError:
    print("Connection failed.")
