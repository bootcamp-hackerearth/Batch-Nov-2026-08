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
    