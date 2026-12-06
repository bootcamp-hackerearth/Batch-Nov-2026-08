

class InsufficientFundsError(Exception):
    pass
 
 
class InvalidAmountError(Exception):
    pass
 
 
class BankAccount:
 
    def __init__(self, balance: float) -> None:
        self.balance: float = balance
 
    def deposit(self, amount: float) -> None:
 
        if amount <= 0:
            raise InvalidAmountError(
                "Deposit amount must be greater than zero"
            )
 
        self.balance += amount
        print("Deposit successful!")
 
    def withdraw(self, amount: float) -> None:
 
        if amount <= 0:
            raise InvalidAmountError(
                "Withdrawal amount must be greater than zero"
            )
 
        if amount > self.balance:
            raise InsufficientFundsError(
                "Insufficient funds!"
            )
 
        self.balance -= amount
        print("Withdrawal successful!")
 
    def display_balance(self) -> None:
        print("Current Balance:", self.balance)
 
 
def main() -> None:
    account = BankAccount(5000)
 
    account.display_balance()
 
    try:
        amount: float = float(input("Enter withdrawal amount: "))
        account.withdraw(amount)
 
    except ValueError:
        print("Please enter a valid number.")
 
    except InvalidAmountError as e:
        print("Error:", e)
 
    except InsufficientFundsError as e:
        print("Error:", e)
 
    else:
        print("Transaction completed successfully.")
 
    finally:
        account.display_balance()
 
 
if __name__ == "__main__":
    main()
 

