# S1-T31 – Inheritance & Method Overriding

## 1. Inheritance
Inheritance allows a child class to use the methods and properties of a parent class.

**Why is it used?**
- To reuse code.
- To avoid writing the same code again.
- To organize related classes.

## 2. Method Overriding
Method overriding happens when a child class defines its own version of a method already available in the parent class.

**Why is it used?**
- To change the behaviour of an inherited method.
- To provide different implementations in child classes.

## 3. Important Terms
- Parent class – The class being inherited.
- Child class – The class that inherits another class.
- Inheritance – Reusing parent class features.
- Method overriding – Redefining a parent method in a child class.

# Example -

class Payment:
    def __init__(self, amount):
        self.amount = amount

    def pay(self):
        return f"Processing payment of {self.amount}"


class CashPayment(Payment):
    def pay(self):  # Method overriding
        return f"Paid {self.amount} in cash"


p1 = Payment(500)
p2 = CashPayment(500)

print(p1.pay())
print(p2.pay())

Output - 
    Processing payment of 500
    Paid 500 in cash

