def calculate(a: float, b: float, operator: str) -> float:
    if operator == "+":
        return a + b
    if operator == "-":
        return a - b
    if operator == "*":
        return a * b
    if operator == "/":
        if b == 0:
            raise ZeroDivisionError("Cannot divide by zero.")
        return a / b
    raise ValueError(f"Unsupported operator: {operator}")


def main() -> None:
    print("=== Four-Operation Calculator ===")
    samples = [(20, 5, "+"), (20, 5, "-"), (20, 5, "*"), (20, 5, "/"), (20, 0, "/")]
    for x, y, op in samples:
        try:
            result = calculate(x, y, op)
            print(f"{x} {op} {y} = {result}")
        except ZeroDivisionError as err:
            print(f"{x} {op} {y} -> Error: {err}")


if __name__ == "__main__":
    main()
