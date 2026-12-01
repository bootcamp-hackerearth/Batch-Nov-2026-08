from app.bank_account import BankAccount
from app.shapes import Circle, Rectangle, Triangle

account = BankAccount("Arun", 5000)
account.deposit(1000)

print("Balance:", account.balance)

shapes = [Circle(5), Rectangle(4, 6), Triangle(3, 4, 5)]

for shape in shapes:
    print("Area:", round(shape.area(), 2))