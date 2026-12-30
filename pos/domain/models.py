from dataclasses import dataclass
from datetime import date, datetime


#valid options from pdf/rules
valid_txn_status={'open', 'completed', 'voided', 'partially_returned', 'returned'}
VALID_TAX_RATES={5, 12, 18, 28}
VALID_TENDER_METHODS={'cash', 'card', 'upi', 'gift_card'}
VALID_APPROVAL_ACTIONS={'discount_override', 'return_no_receipt', 'void'}
VALID_DISCOUNT_REASON={'price_match', 'damaged', 'loyalty_goodwill', 'other'}


def to_paise(rupees: float)-> int:
    #keeping money in paise ints so float rounding doesnt mess up
    return int(round(rupees*100))


def to_whole(value: object)-> int:
    #qty/line no/percent cant be 1.5 or true
    if isinstance(value, bool):
        raise ValueError("must be a whole number")
    if isinstance(value, float):
        if not value.is_integer():
            raise ValueError("must be a whole number")
        return int(value)
    return int(str(value).strip())


def to_rupees(paise: int)-> str:
    #change back to 2 decimal rupees when showing user
    return f"{paise/100:.2f}"


#main bill header
@dataclass
class Txn:
    txn_id: str
    store_id: str
    till_id: str
    cashier_id: str
    business_date: date
    status: str="open"
    subtotal: int=0
    discount_total: int=0
    tax_total: int=0
    grand_total: int=0
    offline: bool=False
    synced_at: datetime|None=None

    def __post_init__(self)-> None:
        #runs right after dataclass creates obj
        if self.status not in valid_txn_status:
            raise ValueError("invalid txn status, check valid_txn_status")


#one item row in bill
@dataclass
class Txn_line:
    txn_id: str
    line_no: int
    sku_id: str
    qty: int
    unit_price: int  #paise, gst included
    line_discount_pct: float=0.0
    tax_rate: int=18
    line_total: int=0


    def __post_init__(self)-> None:
        #check qty, line no, disc % and gst rate
        if isinstance(self.qty, bool) or not isinstance(self.qty, int):
            raise ValueError("qty must be a whole number")
        if self.qty<=0:
            raise ValueError("qty must be atleast 1")
        if isinstance(self.line_no, bool) or not isinstance(self.line_no, int):
            raise ValueError("line no must be a whole number")
        if self.line_no<1:
            raise ValueError("line no must start from 1")
        if self.unit_price<0:
            raise ValueError("unit price cant be negative")
        if not (0<=self.line_discount_pct<=100):
            raise ValueError("discount percent must be 0 to 100")
        if self.tax_rate not in VALID_TAX_RATES:
            raise ValueError("tax rate must be 5, 12, 18 or 28")


#1 payment entry (bill can split cash+card etc)
@dataclass
class Tender:
    txn_id: str
    seq: int
    method: str
    amount: int
    reference: str|None=None  #gateway token or last 4 digits only (no real card num)

    def __post_init__(self)-> None:
        if self.method not in VALID_TENDER_METHODS: 
            raise ValueError("unknown tender method")
        if self.amount<=0:
            raise ValueError("tender amount cant be 0 or negative")
        if self.seq<1:
            raise ValueError("seq no must be >=1")


#log saved whenever manager approves disc/return/void
@dataclass
class Approval_log:
    id: str
    txn_id: str
    action: str
    manager_id: str
    reason_code: str
    created_at: datetime|None=None

    def __post_init__(self)-> None:
        if self.action not in VALID_APPROVAL_ACTIONS:
            raise ValueError("invalid approval action")
        if not self.reason_code or not str(self.reason_code).strip():
            raise ValueError("need a reason code")
        if not self.manager_id or not str(self.manager_id).strip():
            raise ValueError("manager id is missing")


#returned item row
@dataclass
class ReturnLine:
    return_id: str
    original_txn_id: str|None  #None when customer has no reciept
    line_no: int
    qty_returned: int
    refund_amount: int
    created_at: datetime|None=None

    def __post_init__(self)-> None:
        if isinstance(self.qty_returned, bool) or not isinstance(self.qty_returned, int):
            raise ValueError("qty returned must be a whole number")
        if self.qty_returned<1:
            raise ValueError("qty returned must be atleast 1")
        if self.refund_amount<0:
            raise ValueError("refund amount cant be negative")
