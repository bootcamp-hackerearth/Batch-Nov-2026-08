from xml.dom import ValidationErr
from typing import List
from pos.domain.models import Tender

def validate_tender(grandtotal: int, tenders: List[Tender]):
    if not tenders:
        raise ValueError("atleast one tender is required")

    sum_tenders=sum(tender.amount for tender in tenders)
    if sum_tenders< grandtotal:
        raise ValueError("tender short")

    non_cash=sum(tender.amount for tender in tenders if tender.method!="cash")
    cash_tender=sum(tender.amount for tender in tenders if tender.method=="cash")

    cash_due=grandtotal-non_cash
    if cash_due<0:
        raise ValueError("non cash tender cannot exceed grand total")

    if cash_tender > cash_due:
        change=cash_tender-cash_due
    else:
        change=0

    if sum_tenders-change !=grandtotal:
        raise ValueError("tender mismatch")
    
    return {
        "sum_tenders": sum_tenders,
        'cash_due': cash_due,
        'change': change,
    
    }
    



def prepare_tender(
    txn_id: str,
    seq:int,
    method: str,
    amount:int,
    reference: str=None,
    gift_card_balance: dict=None,

    ) -> Tender :

    #this function is to validate the tender method rules like card token onlu , no full path

    m=method.strip().lower()

    if m=="cash":
        return Tender(txn_id, seq, "cash", amount, None)

    if m =="card":
        if not reference or (reference.isdigit() and 13 <= len(reference) <=16):
            raise ValueError("card reference is invalid")

        return Tender(txn_id, seq, "card", amount, reference)

    if m=="upi":
        if not reference:
            raise ValueError("upi reference is required")
        return Tender(txn_id, seq, "upi", amount, reference)

    if m=="gift_card":
        if not gift_card_balance or gift_card_balance.get("balance",0)< amount:
            raise ValueError("insufficient gift card balance")
        return Tender(txn_id, seq, "gift_card", amount, reference)
    
