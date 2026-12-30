import json
from pathlib import Path


class InsufficientFundError(Exception):
    pass


class InvalidAmountError(Exception):
    pass


def withdraw(balance: int, amount: int)-> int:
    # raise custom errors for bad or over-balance amounts
    if amount<=0:
        raise InvalidAmountError("amount must be > 0")
    if amount>balance:
        raise InsufficientFundError("insufficient fund")
    return balance-amount


def save_data(filepath: Path, data: dict)-> None:
    # with block saves json safely and auto-closes file
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load_data(filepath: Path)-> dict:
    # with block reads json safely
    with open(filepath, "r", encoding="utf-8") as f:
        return dict(json.load(f))


# try / except / else / finally validation check
for amt in [213, 0, 9999]:
    try:
        new_bal=withdraw(5000, amt)
    except (InvalidAmountError, InsufficientFundError) as err:
        print("error:", err)
    else:
        print("withdrawn, new balance:", new_bal)
    finally:
        print("done checking:", amt)

data_file=Path(__file__).parent/"data.json"
save_data(data_file, {"store": "S001", "cashier": "C01", "total": 500})
assert data_file.exists()
print("loaded json:", load_data(data_file))
