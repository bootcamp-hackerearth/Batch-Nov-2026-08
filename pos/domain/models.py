# Python models for the txn and txn_line tables (TDD section 13)-day 4 task
from __future__ import annotations
from pos.domain.money import format_paise
from pos.domain.money import is_paise

class Transaction:
    def __init__(self, txn_id, store_id, till_id, cashier_id, business_date,
                 status="open", subtotal=0, discount_total=0, tax_total=0,
                 grand_total=0, offline=False, synced_at=None):
        self.txn_id = txn_id           # UUID created on the till
        self.store_id = store_id       # from store master
        self.till_id = till_id         # till number
        self.cashier_id = cashier_id   # logged-in user
        self.business_date = business_date    # store business date
        self.status = status          # open, completed, voided, partially_returned, returned
        self.subtotal = subtotal              
        self.discount_total = discount_total  
        self.tax_total = tax_total            
        self.grand_total = grand_total        
        self.offline = offline           # True if created offline
        self.synced_at = synced_at       # None until synced

    def __str__(self):
        return (f"Transaction {self.txn_id} | {self.status} | "
                f"total {format_paise(self.grand_total)}")

    def __repr__(self):
        return (f"Transaction(txn_id={self.txn_id!r}, status={self.status!r}, "
                f"grand_total={self.grand_total})")

    def __eq__(self, other):
        return isinstance(other, Transaction) and self.txn_id == other.txn_id

    def __hash__(self):
        return hash(self.txn_id)


class TransactionLine:

    def __init__(self, txn_id, line_no, sku_id, qty, unit_price,
                 line_discount_pct=0, tax_rate=18, line_total=0):
        self.txn_id = txn_id
        self.line_no = line_no                      # starts at 1
        self.sku_id = sku_id
        self.qty = qty                              # 1 or more
        self.unit_price = unit_price                # paise, GST-inclusive
        self.line_discount_pct = line_discount_pct  # 0 to 100
        self.tax_rate = tax_rate                    # 5, 12, 18 or 28
        self.line_total = line_total                # paise, gross after discount

    def __str__(self):
        return (f"Line {self.line_no}: {self.sku_id} x{self.qty} @ {format_paise(self.unit_price)}")

class Tender:
    METHOD: str | None = None
    def __init__(self, txn_id, seq, method, amount, reference=None):
        self.txn_id = txn_id
        self.seq = seq
        self.method = method       #cash, card, upi or gift card
        self.amount =  amount
        self.reference = reference #gateway token or gift card last 4 digits , never a full card number

    def __str__(self):
        return f"Tender {self.seq}: {self.method} {format_paise(self.amount)} "

    def __repr__(self):
        return f"Tender(seq={self.seq!r}, method={self.method!r}, amount={self.amount})"

    def validate(self, gift_card_balance=None):
        """Return an error text, or None if the tender is fine."""
        if self.METHOD is None:
            return "method not allowed"
        if not is_paise(self.amount) or self.amount <= 0:
            return "amount must be a positive whole number of paise"
        if self.reference:                                   # R-07
            digits = self.reference.replace(" ", "").replace("-", "")
            if digits.isdigit() and 13 <= len(digits) <= 16:
                return "full card number not allowed"
        return None


class CashTender(Tender):
    METHOD = "cash"

    def __init__(self, txn_id, seq, amount, reference=None):
        super().__init__(txn_id, seq, "cash", amount, reference)


class ReferenceTender(Tender):
    """Tenders that must carry a gateway reference."""

    def validate(self, gift_card_balance=None):
        error = super().validate(gift_card_balance)
        if error:
            return error
        if not self.reference:
            return "reference required"
        return None


class CardTender(ReferenceTender):
    METHOD = "card"

    def __init__(self, txn_id, seq, amount, reference=None):
        super().__init__(txn_id, seq, "card", amount, reference)


class UpiTender(ReferenceTender):
    METHOD = "upi"

    def __init__(self, txn_id, seq, amount, reference=None):
        super().__init__(txn_id, seq, "upi", amount, reference)


class GiftCardTender(ReferenceTender):
    METHOD = "gift_card"

    def __init__(self, txn_id, seq, amount, reference=None):
        super().__init__(txn_id, seq, "gift_card", amount, reference)

    def validate(self, gift_card_balance=None):
        error = super().validate(gift_card_balance)
        if error:
            return error
        if gift_card_balance is None:
            return "gift card balance check required"
        if self.amount > gift_card_balance:
            return "insufficient gift card balance"
        return None


TENDER_CLASSES = {"cash": CashTender, "card": CardTender,
                  "upi": UpiTender, "gift_card": GiftCardTender}


def make_tender(txn_id, seq, method, amount, reference=None):
    """Build the right Tender subclass for a method name."""
    tender_class = TENDER_CLASSES.get(method, Tender)
    if tender_class is Tender:
        return Tender(txn_id, seq, method, amount, reference)  # validate() says not allowed
    return tender_class(txn_id, seq, amount, reference)

class ApprovalLog:
    """A manager override or approval (table: approval_log)."""

    def __init__(self, id, txn_id, action, manager_id, reason_code=None,
                 created_at=None):
        self.id = id                    # UUID
        self.txn_id = txn_id
        self.action = action            # discount_override, return_no_receipt or void
        self.manager_id = manager_id
        self.reason_code = reason_code  # e.g. price_match, damaged, loyalty_goodwill, other
        self.created_at = created_at    # timestamp

    def __str__(self):
        return f"{self.action} on {self.txn_id} approved by {self.manager_id}"

class ReturnLine:
    """ Quantities returned per line (table: return_line)"""
    def __init__(self, return_id, original_txn_id, line_no, qty_returned,
                 refund_amount, created_at=None):
        self.return_id = return_id              # UUID
        self.original_txn_id = original_txn_id  # the sale being returned against
        self.line_no = line_no
        self.qty_returned = qty_returned        # 1 or more
        self.refund_amount = refund_amount     
        self.created_at = created_at

    def __str__(self):
        return (f"Return {self.return_id}: line {self.line_no} "
                f"x{self.qty_returned} refund {format_paise(self.refund_amount)}")