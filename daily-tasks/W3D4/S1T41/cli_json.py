
import json
from pathlib import Path


DATA_FILE = Path(__file__).parent / "data.json"


def load_data() -> list[dict[str, str]]:
    if not DATA_FILE.exists():
        return []

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        if not isinstance(data, list):
            raise ValueError("JSON data must contain a list.")

        return data

    except json.JSONDecodeError:
        print("Invalid JSON file. Starting with empty data.")
        return []


def save_data(data: list[dict[str, str]]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def main() -> None:
    records = load_data()

    name = input("Enter your name: ").strip()
    role = input("Enter your role: ").strip()

    if not name or not role:
        print("Name and role cannot be empty.")
        return

    new_record = {
        "name": name,
        "role": role
    }

    records.append(new_record)
    save_data(records)

    print("Data saved successfully!")

    print("\nStored Records:")
    for record in records:
        print(f"Name: {record['name']}, Role: {record['role']}")


if __name__ == "__main__":
    main()
