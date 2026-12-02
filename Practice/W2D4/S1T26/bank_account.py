
class BankAccount:

    def __init__(self, name, balance):
        self.name = name
        self.balance = balance
        self.history = []

    def deposit(self, amount):
        self.balance += amount
        self.history.append("Deposited " + str(amount))

    def withdraw(self, amount):
        if amount > self.balance:
            raise ValueError("Insufficient funds")
        else:
            self.balance -= amount
            self.history.append("Withdrawn " + str(amount))

    def display(self):
        print("Name:", self.name)
        print("Balance:", self.balance)
        print("History:", self.history)


account = BankAccount("Gokul", 1000)

account.deposit(500)
account.withdraw(200)

account.display()
