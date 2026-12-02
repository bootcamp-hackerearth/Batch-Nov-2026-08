import time


def timed(func):

    def wrapper():
        start = time.time()

        func()

        end = time.time()

        print("Execution time:", end - start, "seconds")

    return wrapper


@timed
def calculate():
    time.sleep(2)
    print("Calculation completed")


calculate()