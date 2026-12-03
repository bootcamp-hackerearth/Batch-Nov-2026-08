# Custom Exception for Insufficient Funds


class InsufficientFundsError(Exception):
    pass


class InvalidAmountError(Exception):
    pass


balance = 5000

try:
    amount = float(input("Enter amount: "))

    if amount <= 0:
        raise InvalidAmountError("Invalid amount")

    if amount > balance:
        raise InsufficientFundsError("Not enough balance")

    balance = balance - amount

    print("Withdrawal successful")
    print("Remaining balance:", balance)

except InvalidAmountError as e:
    print(e)

except InsufficientFundsError as e:
    print(e)
