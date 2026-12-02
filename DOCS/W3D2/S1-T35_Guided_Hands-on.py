class Money: 
    def __init__(self,amount):
        self.amount=amount

    def __repr__(self):
        return f"money {self.amount}"

    def __str__(self):
        return f"INR{self.amount/100:.2f}"

    def __eq__(self,other):
        return isinstance(other, Money)