
import random


# 1. Multiplication Table using Nested Loops

def mult_table(n=5):
    print("\n--- Multiplication Table ---")

    for i in range(1, n + 1):
        for j in range(1, n + 1):
            print(str(i * j).rjust(4), end="")
        print()


# 2. Number Guessing Game with Attempt Counting

def guess_game():
    print("\n--- Guess the Number ---")

    secret = random.randint(1, 20)
    tries = 0

    print("Pick a number between 1 and 20")

    while True:
        try:
            guess = int(input("Enter your guess: "))
        except ValueError:
            print("Invalid input! Please enter a number.")
            continue

        if guess < 1 or guess > 20:
            print("Please enter a number between 1 and 20.")
            continue

        tries += 1

        if guess == secret:
            print(f"Correct! You guessed it in {tries} attempts.")
            break
        elif guess < secret:
            print("Too low! Try again.")
        else:
            print("Too high! Try again.")


# 3. String Utilities

# Palindrome Check
def is_palindrome(s):
    s = "".join(ch.lower() for ch in s if ch.isalnum())
    return s == s[::-1]


# Word Count
def word_count(s):
    return len(s.split())


# Title Case
def title_case(s):
    words = s.split()
    result = []

    for word in words:
        result.append(word[0].upper() + word[1:].lower())

    return " ".join(result)


# 4. Price Table using F-Strings

def show_prices():
    print("\n--- Product Price Table ---")

    items = [
        ("001", "T-Shirt", 18, 1180.00),
        ("002", "Rice 1kg", 5, 149.00),
        ("003", "Honey 500g", 5, 399.50),
        ("004", "Coffee", 5, 275.00)
    ]

    print(f"{'SKU':<10} {'Product Name':<18} {'GST %':>6} {'Price (INR)':>14}")
    print("-" * 52)

    for sku, name, gst, price in items:
        print(f"{sku:<10} {name:<18} {gst:>5}% {price:>14.2f}")


# Main Program

if __name__ == "__main__":

    mult_table(5)

    guess_game()

    print("\n--- String Utilities ---")

    print("Palindrome:", is_palindrome("Madam"))
    print("Word Count:", word_count("POS and in store"))
    print("Title Case:", title_case("point of sale"))

    show_prices()
