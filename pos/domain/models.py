from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import Optional


valid_txn_status = {"open", "completed", "voided", "partially_returned", "returned"}
VALID_TAX_RATES = {5, 12, 18, 28}
VALID_TENDER_METHODS = {"cash", "card", "upi", "gift_card"}
VALID_APPROVAL_ACTIONS = {"discount_override", "return_no_receipt", "void"}
VALID_DISCOUNT_REASON = {"price_match", "damaged", "loyalty_goodwill", "other"}


def to_paise(rupees: float) -> int:
    # convert rupees to paise int so float rounding doesnt break math (R-06)
    return int(round(rupees * 100))


def to_rupees(paise: int) -> str:
    # format paise as 2 decimal rupees for printing
    return f"{paise / 100:.2f}"


@dataclass
class Txn:
    txn_id: str  # UUID PK created on the till
    store_id: str  # TEXT from store master
    till_id: str  # TEXT till number
    cashier_id: str  # TEXT logged-in user
    business_date: date  # DATE store business date
    status: str = "open"  # TEXT open, completed, voided, partially_returned, returned
    subtotal: int = 0  # paise
    discount_total: int = 0  # paise
    tax_total: int = 0  # paise
    grand_total: int = 0  # paise
    offline: bool = False  # true if created offline
    synced_at: Optional[datetime] = None  # null until synced

    def __post_init__(self) -> None:
        if self.status not in valid_txn_status:
            raise ValueError("invalid txn status, check valid_txn_status")


@dataclass
class Txn_line:
    txn_id: str  # UUID FK part of primary key
    line_no: int  # INTEGER part of primary key, starts at 1
    sku_id: str  # TEXT
    qty: int  # INTEGER 1 or more
    unit_price: int  # paise
    line_discount_pct: float = 0.0  # NUMERIC(5,2) 0 to 100
    tax_rate: int = 18  # INTEGER 5, 12, 18 or 28
    line_total: int = 0  # paise gross after discount

    @staticmethod
    def is_valid_tax(rate: int) -> bool:
        return rate in VALID_TAX_RATES

    def __post_init__(self) -> None:
        if self.qty <= 0:
            raise ValueError("qty must be atleast 1")
        if self.line_no < 1:
            raise ValueError("line no must start from 1")
        if not (0 <= self.line_discount_pct <= 100):
            raise ValueError("discount percent must be 0 to 100")
        if not self.is_valid_tax(self.tax_rate):
            raise ValueError("tax rate must be 5, 12, 18 or 28")


@dataclass
class Tender:
    txn_id: str
    seq: int
    method: str
    amount: int  # paise
    reference: Optional[str] = None

    def __post_init__(self) -> None:
        if self.method not in VALID_TENDER_METHODS:
            raise ValueError("unknown tender method")
        if self.amount <= 0:
            raise ValueError("tender amount cant be 0 or negative")
        if self.seq < 1:
            raise ValueError("seq no must be >= 1")


@dataclass
class Approval_log:
    id: str
    txn_id: str
    action: str
    manager_id: str
    reason_code: str
    created_at: Optional[datetime] = None

    def __post_init__(self) -> None:
        if self.action not in VALID_APPROVAL_ACTIONS:
            raise ValueError("invalid approval action")
        if self.action == "discount_override" and self.reason_code not in VALID_DISCOUNT_REASON:
            raise ValueError("invalid discount reason code")
        if not self.reason_code:
            raise ValueError("need a reason code")
        if not self.manager_id:
            raise ValueError("manager id is missing")
        if self.created_at is None:
            self.created_at = datetime.now(timezone.utc)


@dataclass
class ReturnLine:
    return_id: str  # UUID PK
    original_txn_id: Optional[str]  # UUID FK (None if no receipt)
    line_no: int  # INTEGER
    qty_returned: int  # INTEGER 1 or more
    refund_amount: int  # paise
    created_at: Optional[datetime] = None  # TIMESTAMP

    def __post_init__(self) -> None:
        if self.created_at is None:
            self.created_at = datetime.now(timezone.utc)
        if self.qty_returned < 1:
            raise ValueError("qty returned must be atleast 1")
        if self.refund_amount < 0:
            raise ValueError("refund amount cant be negative")
