
class InsufficientFundsError(Exception):
    """Raised when withdrawal exceeds available balance."""
    pass


class InvalidAmountError(Exception):
    """Raised when transaction amount is invalid."""
    pass


class BankAccount:
    def __init__(self, balance: float = 0.0) -> None:
        self.balance = balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError(
                "Deposit amount must be greater than zero."
            )

        self.balance += amount
        print(f"Deposited: {amount}")

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError(
                "Withdrawal amount must be greater than zero."
            )

        if amount > self.balance:
            raise InsufficientFundsError(
                "Insufficient account balance."
            )

        self.balance -= amount
        print(f"Withdrawn: {amount}")

    def show_balance(self) -> None:
        print(f"Available Balance: {self.balance}")


# Main program
account = BankAccount(1000)

try:
    account.deposit(500)
    account.withdraw(200)
    account.show_balance()

except InvalidAmountError as error:
    print("Invalid Amount:", error)

except InsufficientFundsError as error:
    print("Transaction Failed:", error)
