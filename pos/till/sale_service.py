from multiprocessing.sharedctypes import Value
from xml.dom import ValidationErr
from pip._vendor.truststore._windows import CERT_STORE_ADD_USE_EXISTING
from dataclasses import dataclass
from datetime import date
from typing import Dict, List, Optional
import uuid


from pos.config import Config
from pos.domain.models import Tender, Txn, Txn_line
from pos.domain.tenders import validate_tender
from pos.domain.totals import calculate_transaction_totals


class SalesStore:
    def __init__(self):
        self.transactions: Dict[str, Txn] = {}
        self.lines: Dict[str, List[Txn_line]] = {}
        self.tenders: Dict[str, List[Tender]] = {}
    
    def create_sale(
        store: SalesStore,
        cashier_id: str,
        lines:List[Txn_line],
        tenders: List[Tender],
        txn_id: Optional[date]=None,
        business_date: Optional[date]=None,
        offline: bool=False,
    ) -> dict:

    
        resolved_id=txn_id or str(uuid.uuid4())
        if resolved_id in store.transactions:
            existing = store.transactions[resolved_id]
            return {"txn": existing, "change": 0 , "created": False}


        if not lines:
            raise ValueError("A sale must have at least one line")
        if not tenders:
            raise ValueError("A sale must have at least one tender")

        totals= calculate_transaction_totals(lines)
        if totals["needs_manager_approval"]:
            raise PermissionError("Discount exceeds limit; manager approval required")

        tender_res=validate_tender(totals["grand_total"], tenders)

        txn= Txn(
            txn_id=resolved_id,
            store_id=Config.STORE_ID,
            till_id=Config.TILL_ID,
            cashier_id=cashier_id,
            business_date=business_date or date.today(),
            status="completed",
            subtotal=totals["subtotal"],
            discount_total=totals["discount_total"],
            tax_total=totals["tax_total"],
            grand_total=totals["grand_total"],
            offline=offline,
        )        
        
        store.transactions[resolved_id]=txn
        store.lines[resolved_id]=lines
        store.tenders[resolved_id]=tenders

        return {"txn": txn, "change": tender_res['change_due'], "created": True}

        
        