import json
from pathlib import Path
from typing import Any


FILE_PATH = Path("data.json")


def get_user_data() -> dict[str, Any]:

    name: str = input("Enter name: ")
    age: int = int(input("Enter age: "))
    balance: float = float(input("Enter balance: "))

    return {
        "name": name,
        "age": age,
        "balance": balance
    }


def save_data(data: dict[str, Any]) -> None:

    with open(FILE_PATH, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)

    print("Data saved successfully!")


def read_data() -> None:

    if not FILE_PATH.exists():
        print("Data file not found.")
        return

    with open(FILE_PATH, "r", encoding="utf-8") as file:
        saved_data: dict[str, Any] = json.load(file)

    print("\nSaved User Details:")
    print("Name:", saved_data["name"])
    print("Age:", saved_data["age"])
    print("Balance:", saved_data["balance"])


def main() -> None:
    try:
        user_data: dict[str, Any] = get_user_data()

        save_data(user_data)

        read_data()

    # JSONDecodeError is a subclass of ValueError, so it must be caught
    # first or this handler is unreachable.
    except json.JSONDecodeError as e:
        print("JSON error:", e)

    except ValueError:
        print("Invalid input. Please enter valid numbers.")

    except OSError as e:
        print("File error:", e)

    finally:
        print("Program execution completed.")


if __name__ == "__main__":
    main()