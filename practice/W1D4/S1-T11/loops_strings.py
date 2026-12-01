import random

for number in range(1, 6):
    print(f"\nMultiplication Table of {number}")

    for i in range(1, 11):
        print(f"{number} x {i} = {number * i}")




secret_number = random.randint(1, 10)
attempts = 0

while True:
    guess = int(input("Guess a number between 1 and 10: "))
    attempts += 1

    if guess == secret_number:
        print("Correct! You guessed the number.")
        print("Total attempts:", attempts)
        break

    elif guess < secret_number:
        print("Too low! Try again.")

    else:
        print("Too high! Try again.")




def check_palindrome(text):
    text = text.lower()
    return text == text[::-1]


def count_words(sentence):
    words = sentence.split()
    return len(words)


def convert_title_case(sentence):
    return sentence.title()


print(check_palindrome("madam"))
print(count_words("Python is easy to learn"))
print(convert_title_case("python programming is interesting"))




products = [
    ("Rice", 60),
    ("Sugar", 45),
    ("Milk", 30),
    ("Oil", 150)
]

print("\nProduct Price Table")
print("-" * 30)

print(f"{'Product':<15}{'Price':>10}")
print("-" * 30)

for product, price in products:
    print(f"{product:<15}₹{price:>9.2f}")

print("-" * 30)