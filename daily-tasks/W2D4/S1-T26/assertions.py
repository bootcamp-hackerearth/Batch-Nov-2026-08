
from bank_account import BankAccount
from book_features import Book


# Book class checks
book1 = Book("Python Basics", "John", 2020)

assert book1.title == "Python Basics"
assert book1.author == "John"
assert book1.year == 2020

assert Book.is_valid_year(2020) is True
assert Book.is_valid_year(0) is False

print("Book tests passed!")


# BankAccount checks
account = BankAccount("David", 5000)

account.deposit(1000)
assert account.balance == 6000

account.withdraw(2000)
assert account.balance == 4000

assert len(account.history) == 2

# Check insufficient funds
try:
    account.withdraw(10000)
except ValueError as error:
    assert str(error) == "Insufficient funds."
else:
    raise AssertionError("Expected ValueError was not raised.")

print("BankAccount tests passed!")

print("All assertions passed successfully!")
