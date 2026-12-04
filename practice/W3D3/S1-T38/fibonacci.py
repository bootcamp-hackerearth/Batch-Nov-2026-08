from itertools import islice

def fibonacci():
    a, b = 0, 1

    while True:
        yield a
        a, b = b, a + b


fib = fibonacci()


for value in islice(fib, 10):
    print(value)