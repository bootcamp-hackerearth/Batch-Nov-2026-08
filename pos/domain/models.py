# Python models for the txn and txn_line tables (TDD section 13)-day 4 task
from pos.domain.money import format_paise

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
    def __init__(self, txn_id, seq, method, amount, reference=None):
        self.txn_id = txn_id
        self.seq = seq
        self.method = method       #cash, card, upi or gift card
        self.amount =  amount
        self.reference = reference #gateway token or gift card last 4 digits , never a full card number

    def __str__(self):
        return f"Tender {self.seq}: {self.method} {format_paise(self.amount)} "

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