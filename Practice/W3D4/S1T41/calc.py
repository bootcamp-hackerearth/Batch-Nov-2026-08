#Type hinting is a feature in Python that allows you to indicate the expected data types of variables, function parameters, and return values. It helps improve code readability and can assist with static type checking.


def calculate_total(amount: float, tax: float) -> float:
    return amount + tax


price: float = 1000.0
tax: float = 50.0

result: float = calculate_total(price, tax)

print("Total amount:", result)
