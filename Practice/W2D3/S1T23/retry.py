def retry(max_attempts):

    def decorator(func):

        def wrapper():

            for attempt in range(1, max_attempts + 1):

                try:
                    return func()

                except Exception:
                    print("Attempt", attempt, "failed")

            print("All attempts failed")

        return wrapper

    return decorator


count = 0


@retry(max_attempts=3)
def payment():

    global count
    count += 1

    if count < 3:
        raise ValueError("Payment failed")

    print("Payment successful")


payment()