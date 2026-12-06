from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal


@dataclass
class Transaction:
    """Represents the header of a POS transaction."""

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
    change_given: int = 0


@dataclass
class TransactionLine:
    """Represents an individual product line in a transaction."""

    txn_id: str
    line_no: int
    sku_id: str
    qty: int
    unit_price: int
    line_discount_pct: Decimal
    tax_rate: Decimal
    line_total: int
    discount_reason: str | None = None


@dataclass
class Tender:
    """Represents a payment made for a transaction."""

    txn_id: str
    seq: int
    method: str
    amount: int
    reference: str | None = None


@dataclass
class ApprovalLog:
    """Records manager approvals and transaction overrides."""

    id: int
    txn_id: str
    action: str
    manager_id: str
    reason_code: str
    created_at: datetime


@dataclass
class ReturnLine:
    """Represents quantities returned from an original transaction."""

    return_id: str
    original_txn_id: str
    line_no: int
    qty_returned: int
    refund_amount: int
    created_at: datetime


@dataclass
class NoReceiptReturn:
    """Represents a return without a receipt."""

    return_id: str
    customer_mobile: str
    sku_id: str
    qty_returned: int
    refund_amount: int
    created_at: datetime
    till_id: str | None = None
    business_date: date | None = None