class InsufficientFundError(Exception):
    pass
class InvalidAmountError(Exception):
    pass


def withdraw(balance: int, amount: int)->float:
    # raise custom errors for bad or over-balance amounts
    if amount<=0:
        raise InvalidAmountError("amount must be > 0")
    if amount>balance:
        raise InsufficientFundError("insufficient fund")
    return balance-amount




for amt in [213, 0, 9999]:
    try:
        new_bal=withdraw(5000, amt)
    except (InvalidAmountError, InsufficientFundError) as err:
        print("error:", err)
    else:
        print("withdrawn, new balance:", new_bal)
    finally:
        print("done checking:", amt)


