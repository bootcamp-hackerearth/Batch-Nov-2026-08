from dataclasses import dataclass
from datetime import date , datetime
from typing import Optional


valid_txn_status={'open', 'completed','voided','partially_returned','returned'}
tax=18

@dataclass
class Txn:
    txn_id : str# UUID PK created on the till
    store_id : str #TEXT from store master
    till_id : str # TEXT till number
    cashier_id : str #TEXT logged-in user
    business_date : date #DATE store business date
    status : str = "open" #TEXT open, completed, voided, partially_returned, returned
    subtotal: int =0.00# NUMERIC(12,2)
    discount_total: int =0.00# NUMERIC(12,2)
    tax_total: int =0.00# NUMERIC(12,2)
    grand_total: int =0.00# NUMERIC(12,2)
    offline: bool =False# true if created offline
    synced_at: Optional[datetime] = None # null until synced

    def __post_init__(self):
        if self.status not in valid_txn_status:
            raise ValueError("update the status of the product")

@dataclass
class Txn_line:
    txn_id : str#UUID FK part of primary key
    line_no : int #INTEGER part of primary key, starts at 1
    sku_id : str # TEXT
    qty : int # INTEGER 1 or more
    unit_price : int #NUMERIC(10,2)
    line_discount_pct : float =0.0 #NUMERIC(5,2) 0 to 100
    tax_rate : int =18 # INTEGER 5, 12, 18 or 28
    line_total : int =0# NUMERIC(12,2) gross after discount, per alg

    def __post_init__(self):
        if self.qty <= 0:
            raise ValueError("qty must be >0")
        if self.line_no <1:
            raise ValueError("line no must be >=1")
        if not (0 <=self.line_discount_pct<= 100):
            raise ValueError("discount percent between 0 to 100")
        if self.tax_rate!=tax:
            raise ValueError("tax rate must be 18")





VALID_TENDER_METHODS= {'cash', 'card', 'upi', 'gift_card'}
VALID_APPROVAL_ACTIONS= {'discount_override', 'return_no_receipt', 'void'}
VALID_DISCOUNT_REASON={'price_match',"damaged", "loyalty_goodwill", "other"}


@dataclass
class Tender:
    txn_id: str
    seq: int
    method: str
    amount: int
    reference: Optional[str] = None

    def __post_init__(self):
        if self.method not in VALID_TENDER_METHODS:
            raise ValueError("update the method of the product")
        if self.amount <= 0:
            raise ValueError("amount must be >0")
        if self.seq <1:
            raise ValueError("seq no must be >=1")

@dataclass
class Approval_log:
    id: str
    txn_id: str
    action: str
    manager_id: str
    reason_code: str
    created_at: datetime

    def __post_init__(self):
        if self.action not in VALID_APPROVAL_ACTIONS:
            raise ValueError("update the action of the product")
        if self.reason_code not in VALID_DISCOUNT_REASON:
            raise ValueError("update the reason code of the product")
        if self.manager_id == "":
            raise ValueError("update the manager id of the product")
        if self.created_at is None:
            self.created_at=datetime.now()




@dataclass
class ReturnLine:
    return_id : str #UUID PK
    original_txn_id: str # UUID FK
    line_no : int #INTEGER
    qty_returned : int # INTEGER 1 or more
    refund_amount : int #NUMERIC(12,2)
    created_at : datetime # TIMESTAMP 

    def __post_init__(self):
        if self.created_at is None:
            self.created_at=datetime.now()
        if self.qty_returned<1:
            raise ValueError("qty returned must be >0")
        if self.refund_amount <1:
            raise ValueError("refund amount cannnoet be negative")
        


