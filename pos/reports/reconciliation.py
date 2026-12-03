from collections import defaultdict
from datetime import date
from typing import Any, Dict, List, Optional


class Money:
    # value object in paise (R-06) using dunder methods from W3D2
    def __init__(self, amount: int = 0) -> None:
        self.amount = amount

    def __add__(self, other: "Money") -> "Money":
        return Money(self.amount + other.amount)

    def __sub__(self, other: "Money") -> "Money":
        return Money(self.amount - other.amount)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Money) and self.amount == other.amount

    def __str__(self) -> str:
        return f"{self.amount / 100:.2f}"


def group_by_method(tender_rows: List[tuple[str, int]]) -> Dict[str, int]:
    # uses defaultdict (W2D2) to sum money per payment method
    totals: Dict[str, int] = defaultdict(int)
    for method, amt in tender_rows:
        totals[method] += amt
    return dict(sorted(totals.items()))


def reconcile_till(
    store_id: str,
    till_id: str,
    business_date: date,
    completed_grand_totals: List[int],
    refunds: List[int],
    tender_amounts: List[int],
    changes_given: List[int],
    tender_rows: Optional[List[tuple[str, int]]] = None,
) -> dict[str, Any]:
    # F-08: sum(grand_total) - sum(refunds) must equal sum(tenders) - change
    net_sales = Money(sum(completed_grand_totals)) - Money(sum(refunds))
    net_tenders = Money(sum(tender_amounts)) - Money(sum(changes_given))
    diff = net_sales - net_tenders

    exceptions: List[dict[str, str]] = []
    if diff.amount != 0:
        exceptions.append(
            {
                "store_id": store_id,
                "till_id": till_id,
                "business_date": str(business_date),
                "expected": str(net_sales),
                "actual": str(net_tenders),
                "difference": str(diff),
            }
        )

    by_method = group_by_method(tender_rows) if tender_rows else {}

    return {
        "difference": diff.amount,
        "difference_inr": str(diff),
        "exceptions": exceptions,
        "by_method": by_method,
    }
