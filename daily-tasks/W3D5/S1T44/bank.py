class InsufficientFundsError(Exception):
    """Raised when the withdrawal amount exceeds the balance."""


class InvalidAmountError(Exception):
    """Raised when the amount is zero or negative."""


class BankAccount:
    def __init__(self, balance: float = 1000.0) -> None:
        self.balance = balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError("Deposit amount must be positive")
        self.balance += amount

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError("Withdrawal amount must be positive")
        if amount > self.balance:
            raise InsufficientFundsError("Insufficient account balance")
        self.balance -= amount