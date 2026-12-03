# S1-T34 – Dunder (Magic) Methods

## 1. What are Dunder Methods?

Dunder means Double Underscore. Dunder methods are special methods in Python that start and end with double underscores.

Examples: `__init__()`, `__str__()`, `__len__()`.

## 2. Why are they used?

They define how objects behave when we use built-in Python operations and functions.

## 3. Important Dunder Methods

|    Method    |                      Purpose                     |

| `__init__()` | Initializes an object                            |
| `__str__()`  | Controls the output of print()                   | 
| `__repr__()` | Gives a developer-friendly object representation |
| `__len__()`  | Defines the result of len()                      |
| `__add__()`  | Defines the behaviour of +                       |

## 4. Application in RET-CP-02

Dunder methods can be used in the POS project to display transaction details clearly, calculate the number of items in a transaction, and define how custom objects behave.

Example: Using `__str__()` to display a transaction ID and amount when printing a transaction object.

# EXAMPLE - 

class Transaction:

    def __init__(self, txn_id, amount):
        self.txn_id = txn_id
        self.amount = amount

    def __str__(self):
        return f"Transaction ID: {self.txn_id}, Amount: {self.amount}"


txn = Transaction("T101", 10500)

print(txn)

output - 
    Transaction ID: T101, Amount: 10500