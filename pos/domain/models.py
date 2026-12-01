from datetime import date, datetime
from typing import Optional

VALID_TXN_STATUS = {"open", "completed", "voided", "partially_returned", "returned"}
VALID_TAX_RATES = {5, 12, 18, 28}
VALID_TENDER_METHODS = {"cash", "card", "upi", "gift_card"}
VALID_APPROVAL_ACTIONS = {"discount_override", "return_no_receipt", "void"}
VALID_REASON_CODES = {"price_match", "damaged", "loyalty_goodwill", "other"}


def _is_raw_card_number(reference: Optional[str]) -> bool:
    """Helper function to detect raw 13-19 digit card numbers (PCI-DSS R-07)."""
    if not reference:
        return False
    digits_only = "".join(ch for ch in reference if ch.isdigit())
    return 13 <= len(digits_only) <= 19 and digits_only == reference.replace(" ", "").replace("-", "")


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

        if not self.txn_id or not self.store_id or not self.till_id or not self.cashier_id:
            raise ValueError("txn_id, store_id, till_id, and cashier_id are required")
        if self.status not in VALID_TXN_STATUS:
            raise ValueError(f"Invalid status '{self.status}'. Must be one of {VALID_TXN_STATUS}")
        if any(val < 0 for val in (self.subtotal, self.discount_total, self.tax_total, self.grand_total)):
            raise ValueError("Monetary values cannot be negative")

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

        if not self.txn_id or not self.sku_id:
            raise ValueError("txn_id and sku_id are required")
        if self.line_no < 1:
            raise ValueError("line_no must be >= 1")
        if self.qty < 1:
            raise ValueError("qty must be >= 1")
        if self.unit_price < 0 or self.line_total < 0:
            raise ValueError("unit_price and line_total cannot be negative")
        if not (0 <= self.line_discount_pct <= 100):
            raise ValueError("line_discount_pct must be between 0 and 100")
        if self.tax_rate not in VALID_TAX_RATES:
            raise ValueError(f"tax_rate must be one of {VALID_TAX_RATES}")

    def __str__(self) -> str:
        return f"Line {self.line_no}: {self.sku_id} x{self.qty} @ {self.unit_price}"


class Tender:
    """Model for table 'tender' (Payments for a transaction - TDD Section 13)."""

    def __init__(
        self,
        txn_id: str,
        seq: int,
        method: str,
        amount: int,
        reference: Optional[str] = None,
    ) -> None:
        self.txn_id = txn_id.strip()
        self.seq = seq                                # payment sequence starting at 1
        self.method = method.strip().lower()          # cash, card, upi, gift_card
        self.amount = amount                          # paise (R-06)
        self.reference = reference.strip() if isinstance(reference, str) else reference

        if not self.txn_id:
            raise ValueError("txn_id is required")
        if self.seq < 1:
            raise ValueError("seq must be >= 1")
        if self.method not in VALID_TENDER_METHODS:
            raise ValueError(f"Invalid method '{self.method}'. Must be one of {VALID_TENDER_METHODS}")
        if self.amount <= 0:
            raise ValueError("amount must be > 0")
        if self.method == "card" and not self.reference:
            raise ValueError("Card tender requires a gateway token reference")
        if _is_raw_card_number(self.reference):
            raise ValueError("Raw card numbers must never be stored (PCI-DSS R-07)")

    def __str__(self) -> str:
        return f"Tender {self.seq}: {self.method} {self.amount}"


class ApprovalLog:
    """Model for table 'approval_log' (Overrides and approvals - TDD Section 13)."""

    def __init__(
        self,
        id: str,
        txn_id: str,
        action: str,
        manager_id: str,
        reason_code: Optional[str] = None,
        created_at: Optional[datetime] = None,
    ) -> None:
        self.id = id.strip()                          # UUID PK
        self.txn_id = txn_id.strip()
        self.action = action.strip().lower()          # discount_override, return_no_receipt, void
        self.manager_id = manager_id.strip()
        self.reason_code = reason_code.strip().lower() if isinstance(reason_code, str) else reason_code
        self.created_at = created_at or datetime.now()

        if not self.id or not self.txn_id or not self.manager_id:
            raise ValueError("id, txn_id, and manager_id are required")
        if self.action not in VALID_APPROVAL_ACTIONS:
            raise ValueError(f"Invalid action '{self.action}'. Must be one of {VALID_APPROVAL_ACTIONS}")
        if self.reason_code is not None and self.reason_code not in VALID_REASON_CODES:
            raise ValueError(f"Invalid reason_code '{self.reason_code}'. Must be one of {VALID_REASON_CODES}")

    def __str__(self) -> str:
        return f"{self.action} on {self.txn_id} approved by {self.manager_id}"


# Table-name aliases
Txn = Transaction
TxnLine = TransactionLine
Approval_log = ApprovalLog
