import random


# 1. Print a Multiplication Table with Nested Loops
def print_multiplication_table(size: int = 5) -> None:
    print(f"=== {size}x{size} Multiplication Table ===")
    for row in range(1, size + 1):
        row_cells = []
        for col in range(1, size + 1):
            row_cells.append(f"{row * col:4d}")
        print(" ".join(row_cells))


# 2. Number-Guessing Game with Attempt Counting
def play_guessing_game(secret: int | None = None, simulated_guesses: list[int] | None = None) -> int:
    target = secret if secret is not None else random.randint(1, 20)
    attempts = 0
    print("\n=== Number-Guessing Game (1 to 20) ===")

    if simulated_guesses is not None:
        for guess in simulated_guesses:
            attempts += 1
            if guess < target:
                print(f"Attempt {attempts}: {guess} -> Too low")
            elif guess > target:
                print(f"Attempt {attempts}: {guess} -> Too high")
            else:
                print(f"Attempt {attempts}: {guess} -> Correct! Found in {attempts} attempts.")
                return attempts
        return attempts

    while True:
        attempts += 1
        guess = int(input(f"Attempt {attempts} - Enter guess (1-20): "))
        if guess < target:
            print("Too low!")
        elif guess > target:
            print("Too high!")
        else:
            print(f"Correct! You guessed it in {attempts} attempts.")
            return attempts


# 3. String Utilities: Palindrome Check, Word Count, Title-Case
def is_palindrome(text: str) -> bool:
    cleaned = "".join(ch.lower() for ch in text if ch.isalnum())
    return cleaned == cleaned[::-1]


def count_words(text: str) -> int:
    return len(text.split())


def to_title_case(text: str) -> str:
    return text.strip().title()


# 4. Format a Price Table with f-Strings
def format_price_table(items: list[tuple[str, str, int, float]]) -> str:
    header = f"{'SKU':<10} | {'Product Name':<22} | {'GST %':>5} | {'Price (INR)':>12}"
    separator = "-" * len(header)
    lines = [header, separator]
    for sku, name, gst, price in items:
        lines.append(f"{sku:<10} | {name:<22} | {gst:>4}% | {price:>12.2f}")
    return "\n".join(lines)


if __name__ == "__main__":
    print_multiplication_table(5)
    play_guessing_game(secret=14, simulated_guesses=[6, 18, 14])

    print("\n=== String Utilities ===")
    print("Palindrome ('Madam'):", is_palindrome("Madam"))
    print("Word count ('Retail POS checkout system'):", count_words("Retail POS checkout system"))
    print("Title case ('  organic green tea  '):", to_title_case("  organic green tea  "))

    print("\n=== Formatted Price Table ===")
    sample_items = [
        ("SKU-101", "Cotton Shirt", 18, 1180.00),
        ("SKU-102", "Running Shoes", 18, 2499.00),
        ("SKU-103", "Basmati Rice 5kg", 5, 450.50),
    ]
    print(format_price_table(sample_items))
