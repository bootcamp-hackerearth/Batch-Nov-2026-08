# Python models for the txn and txn_line tables (TDD section 13)-day 4 task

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
                f"total {self.grand_total}")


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
        return (f"Line {self.line_no}: {self.sku_id} x{self.qty} "
                f"@ {self.unit_price}")