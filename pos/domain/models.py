from datetime import date, datetime
from typing import Optional

VALID_TXN_STATUS = {"open", "completed", "voided", "partially_returned", "returned"}
VALID_TAX_RATES = {5, 12, 18, 28}


class Transaction:
    """Model for table 'txn' (Transaction header - TDD Section 13)."""

    def __init__(
        self,
        txn_id: str,
        store_id: str,
        till_id: str,
        cashier_id: str,
        business_date: str | date,
        status: str = "open",
        subtotal: int = 0,
        discount_total: int = 0,
        tax_total: int = 0,
        grand_total: int = 0,
        offline: bool = False,
        synced_at: Optional[datetime] = None,
    ) -> None:
        self.txn_id = txn_id.strip()                  # UUID created on the till
        self.store_id = store_id.strip()              # from store master
        self.till_id = till_id.strip()                # till number
        self.cashier_id = cashier_id.strip()          # logged-in user
        self.business_date = business_date            # store business date
        self.status = status.strip().lower()          # open, completed, voided, partially_returned, returned
        self.subtotal = subtotal                      # paise (R-06)
        self.discount_total = discount_total          # paise (R-06)
        self.tax_total = tax_total                    # paise (R-06)
        self.grand_total = grand_total                # paise (R-06)
        self.offline = offline                        # True if created offline
        self.synced_at = synced_at                    # None until synced

        if self.status not in VALID_TXN_STATUS:
            raise ValueError(f"Invalid status '{self.status}'. Must be one of {VALID_TXN_STATUS}")

    def __str__(self) -> str:
        return f"Transaction {self.txn_id} | {self.status} | total {self.grand_total}"


class TransactionLine:
    """Model for table 'txn_line' (Lines of a transaction - TDD Section 13)."""

    def __init__(
        self,
        txn_id: str,
        line_no: int,
        sku_id: str,
        qty: int,
        unit_price: int,
        line_discount_pct: float = 0,
        tax_rate: int = 18,
        line_total: int = 0,
    ) -> None:
        self.txn_id = txn_id.strip()
        self.line_no = line_no                        # starts at 1
        self.sku_id = sku_id.strip()
        self.qty = qty                                # 1 or more
        self.unit_price = unit_price                  # paise, GST-inclusive
        self.line_discount_pct = line_discount_pct    # 0 to 100
        self.tax_rate = tax_rate                      # 5, 12, 18 or 28
        self.line_total = line_total                  # paise, gross after discount

        if self.line_no < 1:
            raise ValueError("line_no must be >= 1")
        if self.qty < 1:
            raise ValueError("qty must be >= 1")
        if not (0 <= self.line_discount_pct <= 100):
            raise ValueError("line_discount_pct must be between 0 and 100")
        if self.tax_rate not in VALID_TAX_RATES:
            raise ValueError(f"tax_rate must be one of {VALID_TAX_RATES}")

    def __str__(self) -> str:
        return f"Line {self.line_no}: {self.sku_id} x{self.qty} @ {self.unit_price}"


# Aliases matching table names so both naming conventions work seamlessly
Txn = Transaction
TxnLine = TransactionLine
