def calculator(num1: float, num2: float, operator: str) -> float:

    if operator == "+":
        return num1 + num2

    elif operator == "-":
        return num1 - num2

    elif operator == "*":
        return num1 * num2

    elif operator == "/":
        if num2 == 0:
            raise ZeroDivisionError("Cannot divide by zero")
        return num1 / num2

    else:
        raise ValueError("Invalid operator")


def main() -> None:
    try:
        num1: float = float(input("Enter first number: "))
        num2: float = float(input("Enter second number: "))
        operator: str = input("Enter operator (+, -, *, /): ")

        result: float = calculator(num1, num2, operator)

    except ValueError as e:
        print("Error:", e)

    except ZeroDivisionError as e:
        print("Error:", e)

    else:
        print("Result:", result)
        print("Calculation successful!")

    finally:
        print("Calculator closed.")


if __name__ == "__main__":
    main()