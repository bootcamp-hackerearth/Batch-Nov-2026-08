class InsufficientFundsError(Exception):
    pass


class InvalidAmountError(Exception):
    pass


def withdraw(amount, balance):

    if amount <= 0:
        raise InvalidAmountError("Invalid amount")

    if amount > balance:
        raise InsufficientFundsError("Not enough balance")

    return balance - amount