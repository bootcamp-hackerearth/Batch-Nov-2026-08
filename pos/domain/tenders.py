from typing import Dict, List, Optional
from pos.domain.exceptions import PciViolationError, TenderShortError
from pos.domain.models import Tender


def validate_tender(grand_total: int, tenders: List[Tender]) -> dict[str, int]:
    # check if customer gave at least 1 payment
    if not tenders:
        raise ValueError("atleast one tender is required")

    sum_tenders = sum(t.amount for t in tenders)
    # did they pay enough?
    if sum_tenders < grand_total:
        raise TenderShortError("tender short")

    # split non-cash vs cash because change is only given for cash
    non_cash = sum(t.amount for t in tenders if t.method != "cash")
    cash_tender = sum(t.amount for t in tenders if t.method == "cash")

    cash_due = grand_total - non_cash
    if cash_due < 0:
        raise ValueError("non cash tender cant exceed grand total")

    change = (cash_tender - cash_due) if cash_tender > cash_due else 0

    # final check (R-08)
    if sum_tenders - change != grand_total:
        raise ValueError("tender mismatch, math didnt add up")

    return {
        "sum_tenders": sum_tenders,
        "cash_due": cash_due,
        "change": change,
    }


def make_tender(
    txn_id: str,
    seq: int,
    method: str,
    amount: int,
    reference: Optional[str] = None,
    gift_card_balance: Optional[Dict[str, int]] = None,
) -> Tender:
    # check tender rules for cash, card, upi, gift card (F-05)
    m = method.strip().lower()

    if m == "cash":
        return Tender(txn_id, seq, "cash", amount, None)

    if m == "card":
        # pci rule R-07: never store 13-16 digit card number, only gateway token
        digits = "".join(ch for ch in (reference or "") if ch.isdigit())
        if not reference or (13 <= len(digits) <= 16):
            raise PciViolationError("card needs gateway token only, dont pass real card num")
        return Tender(txn_id, seq, "card", amount, reference.strip())

    if m == "upi":
        if not reference:
            raise ValueError("upi ref is missing")
        return Tender(txn_id, seq, "upi", amount, reference.strip())

    if m == "gift_card":
        # check balance on gift card and keep only last 4 digits
        if not reference or not gift_card_balance or gift_card_balance.get(reference, 0) < amount:
            raise ValueError("gift card invalid or balance too low")
        return Tender(txn_id, seq, "gift_card", amount, reference[-4:])

    raise ValueError(f"unknown tender method: {method}")
