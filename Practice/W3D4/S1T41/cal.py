
try:
    num1 = float(input("Enter first number: "))
    num2 = float(input("Enter second number: "))

    if num2 == 0:
        raise ValueError("Cannot divide by zero")

    result = num1 / num2

except ValueError as error:
    print("Error:", error)

else:
    print("Result:", result)

finally:
    print("Calculator completed")
