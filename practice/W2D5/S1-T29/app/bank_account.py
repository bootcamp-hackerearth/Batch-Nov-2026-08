
class BankAccount:
    def __init__(self, name, balance):
        self.name = name
        self.__balance = balance
        self.history = []

    @property
    def balance(self):
        return self.__balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")

        self.__balance += amount
        self.history.append(f"Deposited: {amount}")

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be positive")

        if amount > self.__balance:
            raise ValueError("Insufficient balance")

        self.__balance -= amount
        self.history.append(f"Withdrawn: {amount}")


account = BankAccount("Arun", 5000)

account.deposit(1000)
account.withdraw(500)

print("Balance:", account.balance)

# This will raise AttributeError:
# account.balance = 10000
