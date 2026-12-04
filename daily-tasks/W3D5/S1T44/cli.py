from calculator import calculate


def main() -> None:
    try:
        a = float(input("Enter first number: "))
        operator = input("Enter operator (+, -, *, /): ")
        b = float(input("Enter second number: "))

        result = calculate(a, b, operator)
        print(f"Result: {result}")

    except ValueError as error:
        print(f"Input error: {error}")
    except ZeroDivisionError as error:
        print(f"Calculation error: {error}")


if __name__ == "__main__":
    main()