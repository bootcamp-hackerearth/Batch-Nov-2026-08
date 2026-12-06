class Money:
    # holds paise as int and uses + - for eod math
    def __init__(self, amount=0):
        self.amount=amount

    def __add__(self, other):
        return Money(self.amount+other.amount)  # so Money + Money works

    def __sub__(self, other):
        return Money(self.amount-other.amount)  # so Money - Money works

    def __str__(self):
        return f"{self.amount/100:.2f}"  # print back with 2 decimal rupees


def reconcile_till(store_id, till_id, business_date, sales, refunds, tenders, changes):
    # eod check: net sales vs net money actually in till
    expected=Money(sum(sales))-Money(sum(refunds))  # how much money till should have
    actual=Money(sum(tenders))-Money(sum(changes))  # money cashier took minus change given
    diff=expected-actual

    exceptions=[]
    if diff.amount!=0:
        # save mismatch details if expected != actual
        exceptions.append({
            "store_id": store_id,
            "till_id": till_id,
            "business_date": str(business_date),
            "expected": str(expected),
            "actual": str(actual),
            "difference": str(diff),
        })

    return {"difference": diff.amount, "difference_inr": str(diff), "exceptions": exceptions}
