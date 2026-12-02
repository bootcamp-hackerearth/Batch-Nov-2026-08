def multiplier(n):
    def multiply(number):
        return number * n

    return multiply


double = multiplier(2)
triple = multiplier(3)

print(double(5))
print(triple(5))