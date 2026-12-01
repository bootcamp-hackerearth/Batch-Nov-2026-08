class BankAccount:

    def __init__(self, name, balance):
        self.name = name
        self.balance = balance
        self.history = []

    def deposit(self, amount):

        if amount <= 0:
            raise ValueError("Invalid deposit amount")

        self.balance += amount
        self.history.append("Deposited: " + str(amount))

    def withdraw(self, amount):

        if amount <= 0:
            raise ValueError("Invalid withdrawal amount")

        if amount > self.balance:
            raise ValueError("Insufficient funds")

        self.balance -= amount
        self.history.append("Withdrawn: " + str(amount))

    def display(self):
        print("Name:", self.name)
        print("Balance:", self.balance)
        print("History:", self.history)


account = BankAccount("Arun", 5000)

account.deposit(2000)
account.withdraw(1000)

account.display()