def even_numbers(limit):
    for num in range(0, limit + 1):
        if num % 2 == 0:
            yield num


for value in even_numbers(10):
    print(value)