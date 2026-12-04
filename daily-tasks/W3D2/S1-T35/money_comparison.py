
class Money:
    def __init__(self, amount, currency):
        self.amount = amount
        self.currency = currency

    def __str__(self):
        return f"{self.currency} {self.amount:.2f}"

    def __repr__(self):
        return f"Money({self.amount!r}, {self.currency!r})"

    def __eq__(self, other):
        if not isinstance(other, Money):
            return NotImplemented

        return (
            self.amount == other.amount
            and self.currency == other.currency
        )

    def __lt__(self, other):
        if not isinstance(other, Money):
            return NotImplemented

        if self.currency != other.currency:
            raise ValueError("Cannot compare different currencies.")

        return self.amount < other.amount


money1 = Money(500, "INR")
money2 = Money(1000, "INR")
money3 = Money(500, "INR")

print(money1 == money3)
print(money1 < money2)

money_list = [money2, money1, Money(250, "INR")]
print(sorted(money_list))
