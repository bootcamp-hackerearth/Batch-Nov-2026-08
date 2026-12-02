class BankAccount:
    def __init__(self, user, balance):
        self.user = user
        self._balance = balance

    @property
    def balance(self):
        return self._balance

    def deposit(self, amount):
        self._balance = self._balance + amount

    def withdraw(self, amount):
        if amount > self._balance:
            print("Not enough money")
        else:
            self._balance = self._balance - amount

acc = BankAccount("Gokul", 100)
acc.deposit(50)
print(acc.balance)      # 150
acc.balance = 999       # AttributeError, so it is read-only