
class BankAccount:
    def __init__(self, account_holder, balance):
        self.account_holder = account_holder
        self._balance = balance

    @property
    def balance(self):
        return self._balance

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self._balance += amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if amount > self._balance:
            raise ValueError("Insufficient balance.")
        self._balance -= amount


account = BankAccount("Arun", 5000)

print("Account Holder:", account.account_holder)
print("Initial Balance:", account.balance)

account.deposit(1000)
print("After Deposit:", account.balance)

account.withdraw(2000)
print("After Withdrawal:", account.balance)

# Direct modification should raise AttributeError
try:
    account.balance = 10000
except AttributeError:
    print("Direct balance modification is not allowed.")
