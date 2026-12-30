from pos.domain.exceptions import PciViolationError, TenderShortError
from pos.domain.models import Tender


def validate_tender(grand_total: int, tenders: list)-> dict:
    if not tenders:
        raise ValueError("atleast one tender is required")

    total_paid=sum(t.amount for t in tenders)    #add up all money customer paid
    if total_paid<grand_total:
        raise TenderShortError("tender short")  #err when customer pays less than bill

    non_cash=sum(t.amount for t in tenders if t.method!="cash")    
    #split cash and non-cash cuz u cant give change on card/upi/gc
    cash_paid=sum(t.amount for t in tenders if t.method=="cash")

    cash_due=grand_total-non_cash     #how much left to pay by cash
    if cash_due<0:
        raise ValueError("non cash tender cant exceed grand total")

    change=(cash_paid-cash_due) if cash_paid>cash_due else 0    #give change only if cash paid > cash needed


    return {"sum_tenders": total_paid, "cash_due": cash_due, "change": change}


def make_tender(
    txn_id: str,
    seq: int,
    method: str,
    amount: int,
    reference=None,
    gc_balances=None,
)-> Tender:   #what this do is ensure the payment method is valid and create a tender object
    
    m=str(method or "").strip().lower()
    ref=str(reference).strip() if reference is not None else ""

    if m=="cash":
        return Tender(txn_id, seq, "cash", amount, None)  #cash doesnt need ref

    if m=="card":
        #pull only digits so spaces/dashes cant hide real card num
        digits="".join(ch for ch in ref if ch.isdigit())
        if not ref or (13<=len(digits)<=16):
            raise PciViolationError("card needs gateway token only, dont pass real card num")
        return Tender(txn_id, seq, "card", amount, ref[-4:])

    if m=="upi":
        #upi always needs ref id
        if not ref:
            raise ValueError("upi ref is missing")
        return Tender(txn_id, seq, "upi", amount, ref[-4:])

    if m=="gift_card":
        #check gc balance & store only last 4 digits
        if not ref or not gc_balances or gc_balances.get(ref, 0)<amount:
            raise ValueError("gift card invalid or balance too low")
        return Tender(txn_id, seq, "gift_card", amount, ref[-4:])

    raise ValueError(f"unknown tender method: {method}")
