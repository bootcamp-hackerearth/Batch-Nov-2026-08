from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal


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
    synced_at: datetime | None = None

    def __post_init__(self):
        if self.status not in ["open", "completed", "voided"]:
            raise ValueError("Invalid transaction status")

        if min(self.subtotal, self.discount_total,
               self.tax_total, self.grand_total) < 0:
            raise ValueError("Money cannot be negative")

    def __str__(self):
        return f"Transaction {self.txn_id} | {self.status} | total {self.grand_total}"


@dataclass
class TransactionLine:
    txn_id: str
    line_no: int
    sku_id: str
    qty: int
    unit_price: int
    line_discount_pct: Decimal = 0
    tax_rate: Decimal = 0
    line_total: int = 0

    def __post_init__(self):
        if self.qty <= 0:
            raise ValueError("Quantity must be greater than zero")

        if not 0 <= self.line_discount_pct <= 100:
            raise ValueError("Invalid discount percentage")

    def __str__(self):
        return f"Line {self.line_no}: {self.sku_id} x{self.qty} @ {self.unit_price}"


@dataclass
class Tender:
    txn_id: str
    seq: int
    method: str
    amount: int
    reference: str | None = None

    def __post_init__(self):
        if self.method not in ["cash", "card", "upi", "gift_card"]:
            raise ValueError("Invalid payment method")

        if self.amount <= 0:
            raise ValueError("Amount must be positive")

        if self.method == "card":
            if self.reference and self.reference.isdigit() and len(self.reference) >= 13:
                raise ValueError("Full card number is not allowed")

    def __str__(self):
        return f"Tender {self.seq}: {self.method} {self.amount}"


@dataclass
class ApprovalLog:
    id: str
    txn_id: str
    action: str
    manager_id: str
    reason_code: str
    created_at: datetime = field(default_factory=datetime.now)

    def __post_init__(self):
        if self.action not in [
            "discount_override", "void",
            "return_override", "no_receipt_return"
        ]:
            raise ValueError("Invalid approval action")

        if self.reason_code not in [
            "price_match", "damaged",
            "loyalty_goodwill", "customer_request", "other"
        ]:
            raise ValueError("Invalid reason code")

    def __str__(self):
        return f"{self.action} on {self.txn_id} approved by {self.manager_id}"


@dataclass
class ReturnLine:
    return_id: str
    original_txn_id: str
    line_no: int
    qty_returned: int
    refund_amount: int
    created_at: datetime