
from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional

def validate_paise(value, field_name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{field_name} must be an integer amount in paise")

    if value < 0:
        raise ValueError(f"{field_name} cannot be negative")

# Transaction header
@dataclass
class Transaction:
    txn_id: str
    store_id: str
    till_id: str
    cashier_id: str
    business_date: date
    status: str
    subtotal: int
    discount_total: int
    tax_total: int
    grand_total: int
    offline: bool
    synced_at: datetime = None

    def __post_init__(self):
        validate_paise(self.subtotal, "Subtotal")
        validate_paise(self.discount_total, "Discount total")
        validate_paise(self.tax_total, "Tax total")
        validate_paise(self.grand_total, "Grand total")


# Transaction lines
@dataclass
class TransactionLine:
    txn_id: str
    line_no: int
    sku_id: str
    qty: int
    unit_price: int
    line_discount_pct: float
    tax_rate: float
    line_total: int

    def __post_init__(self):
        validate_paise(self.unit_price, "Unit price")
        validate_paise(self.line_total, "Line total")


VALID_TENDER_METHODS = {"cash", "card", "upi", "gift_card"}

VALID_APPROVAL_ACTIONS = {
    "discount_override",
    "return_no_receipt",
    "void"
}

VALID_DISCOUNT_REASONS = {
    "price_match",
    "damaged",
    "loyalty_goodwill",
    "other"
}


# Payments made for a transaction
@dataclass
class Tender:
    txn_id: str
    seq: int
    method: str
    amount: int
    reference: Optional[str] = None
    gateway_token: Optional[str] = None

    def __post_init__(self):
        if self.method not in VALID_TENDER_METHODS:
            raise ValueError("Invalid payment method")

        if self.seq < 1:
            raise ValueError("Sequence number must be at least 1")

        validate_paise(self.amount, "Tender amount")

        if self.amount <= 0:
            raise ValueError("Payment amount must be greater than 0")

        if self.method == "card":
            if not self.gateway_token or not self.gateway_token.strip():
                raise ValueError("Card gateway token is required")

            if self.reference is not None:
                raise ValueError("Use gateway_token for card payments")

        elif self.gateway_token is not None:
            raise ValueError("Gateway token is only allowed for card payments")



# Records manager approvals and overrides
@dataclass
class ApprovalLog:
    id: str
    txn_id: str
    action: str
    manager_id: str
    reason_code: str
    created_at: Optional[datetime] = None

    def __post_init__(self):
        if self.action not in VALID_APPROVAL_ACTIONS:
            raise ValueError("Invalid approval action")

        if self.reason_code not in VALID_DISCOUNT_REASONS:
            raise ValueError("Invalid reason code")

        if not self.manager_id.strip():
            raise ValueError("Manager ID cannot be empty")

        if self.created_at is None:
            self.created_at = datetime.now()



@dataclass
class ReturnLine:
    return_id: str
    original_txn_id: str
    line_no: int
    qty_returned: int
    refund_amount: int
    created_at: Optional[datetime] = None

    def __post_init__(self):
        if self.line_no < 1:
            raise ValueError("Line number must be at least 1")

        if self.qty_returned < 1:
            raise ValueError("Returned quantity must be at least 1")

        if self.refund_amount <= 0:
            raise ValueError("Refund amount must be greater than 0")

        if self.created_at is None:
            self.created_at = datetime.now()
