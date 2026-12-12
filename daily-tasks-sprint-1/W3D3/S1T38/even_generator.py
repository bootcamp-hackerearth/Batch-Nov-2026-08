def even_numbers(limit):
    for num in range(0, limit + 1, 2):
        yield num


# Main program
print("Even Numbers Generator")

for number in even_numbers(20):
    print(number)