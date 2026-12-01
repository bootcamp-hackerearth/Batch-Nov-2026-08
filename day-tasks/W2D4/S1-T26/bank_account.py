
class BankAccount:
    def __init__(self, account_holder, balance=0):
        self.account_holder = account_holder
        self.balance = balance
        self.history = []

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")

        self.balance += amount
        self.history.append(f"Deposited: {amount}")

        print(f"Deposit successful: {amount}")

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")

        if amount > self.balance:
            raise ValueError("Insufficient funds.")

        self.balance -= amount
        self.history.append(f"Withdrawn: {amount}")

        print(f"Withdrawal successful: {amount}")

    def display_balance(self):
        print("Account Holder:", self.account_holder)
        print("Current Balance:", self.balance)

    def display_history(self):
        print("\nTransaction History:")

        for transaction in self.history:
            print(transaction)


# Create bank account
account1 = BankAccount("John", 5000)

# Perform transactions
account1.deposit(2000)
account1.withdraw(1500)

# Display balance and history
account1.display_balance()
account1.display_history()
