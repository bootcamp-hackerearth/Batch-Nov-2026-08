
from book import Book
from bank_account import BankAccount

book = Book("Python", "John", 2022)

assert book.title == "Python"
assert Book.check_year(2022) == True

account = BankAccount("Gokul", 1000)

account.deposit(500)
assert account.balance == 1500

account.withdraw(200)
assert account.balance == 1300

print("All tests passed!")
