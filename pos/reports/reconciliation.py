from datetime import date
from typing import List


class Money:

    def __init__(self, amount):
        self.amount=amount
    
    def __add__(self,other:"Money"):
        return Money(self.amount + other.amount)

    def __add__(self,other:"Money"):
        return Money(self.amount - other.amount)

    def __str__(self):
        return f"{self.amount/100:.2f}"




def reconcile_till(
    store_id: str,
    till_id: str,
    business_date: date,
    completed_grand_totals: List[int],
    refunds: List[int],
    tender_amounts: List[int],
    changes_given: List[int],
) -> dict:
    """
    F-08: sum(grand_total) - sum(refunds) must equal sum(tenders) - change.
    Any difference is listed in exceptions.
    """
    net_sales = Money(sum(completed_grand_totals)) - Money(sum(refunds))
    net_tenders = Money(sum(tender_amounts)) - Money(sum(changes_given))
    diff = net_sales - net_tenders

    exceptions = []
    if diff.amount != 0:
        exceptions.append({
            "store_id": store_id,
            "till_id": till_id,
            "business_date": str(business_date),
            "expected": str(net_sales),
            "actual": str(net_tenders),
            "difference": str(diff),
        })

    return {
        "difference": diff.amount,
        "difference_inr": str(diff),
        "exceptions": exceptions,
    }