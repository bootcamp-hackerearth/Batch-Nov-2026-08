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
    line_discount_pct : int #NUMERIC(5,2) 0 to 100
    tax_rate : int # INTEGER 5, 12, 18 or 28
    line_total : int# NUMERIC(12,2) gross after discount, per alg

    def __post_init__(self):
        if self.qty <= 0:
            raise ValueError("qty must be >0")
        if self.line_no <1:
            raise ValueError("line no must be >=1")
        if not (0 <=self.line_discount_pct<= 15):
            raise ValueError("discount percent between 0 to 15")
        if self.tax_rate!=tax:
            raise ValueError("tax rate must be 18")


