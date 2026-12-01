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