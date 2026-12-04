from itertools import islice


def fibonacci():
    a, b = 0, 1

    while True:
        yield a
        a, b = b, a + b


# Main program
print("First 15 Fibonacci Numbers:")

for number in islice(fibonacci(), 15):
    print(number, end=" ")