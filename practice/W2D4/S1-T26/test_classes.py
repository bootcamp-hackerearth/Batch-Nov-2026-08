from book import Book
from book_features import Book as AdvancedBook
from bank_acc import BankAccount


# Book tests
b1 = Book("Python", "John", 2022)

assert b1.title == "Python"
assert b1.author == "John"


# Book features tests
b2 = AdvancedBook("Java", "David", 2023)

assert AdvancedBook.validate_year(2024) == True
assert AdvancedBook.validate_year(3000) == False

assert AdvancedBook.book_count == 1


# Bank account tests
account = BankAccount("Ram", 5000)

account.deposit(1000)
assert account.balance == 6000

account.withdraw(2000)
assert account.balance == 4000

# Insufficient funds test
try:
    account.withdraw(10000)
    assert False, "Expected ValueError"

except ValueError:
    print("Insufficient funds test passed")


print("All tests passed!")