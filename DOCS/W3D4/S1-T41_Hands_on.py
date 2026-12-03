import json
from pathlib import Path

class InsufficientFundError(Exception):
    pass

class InvalidAmountError(Exception):
    pass


def withdraw(balance: int, amount: int)-> int:

    if amount<=0:
        raise InvalidAmountError("Amount cannot be zero")
    elif amount>balance:
        raise InsufficientFundError("Insufficient fund")
    else:
        print("Withdrawal successful")
        return balance-amount

def save_date(filepath, data: dict)-> None:
    with open(filepath, 'w') as f:
        json.dump(data, f )



amount=213
balance=5000

print(withdraw(balance, amount))


save_date('.data.json',{"username":"raju", "password":"hahahuhu123"})

assert Path("data.json").exists()