
# Transaction Header Model
# Represents the txn table


class Transaction:

    def __init__(
        self,
        txn_id,
        store_id,
        till_id,
        cashier_id,
        business_date,
        status="open",
        subtotal=0,
        discount_total=0,
        tax_total=0,
        grand_total=0,
        offline=False,
        synced_at=None
    ):

        if not txn_id:
            raise ValueError("Transaction ID cannot be empty")

        if not store_id:
            raise ValueError("Store ID cannot be empty")

        if not till_id:
            raise ValueError("Till ID cannot be empty")

        if not cashier_id:
            raise ValueError("Cashier ID cannot be empty")

        if status not in ["open", "completed", "voided",
                          "partially_returned", "returned"]:
            raise ValueError("Invalid transaction status")

        if min(subtotal, discount_total, tax_total, grand_total) < 0:
            raise ValueError("Transaction amounts cannot be negative")

        self.txn_id = txn_id
        self.store_id = store_id
        self.till_id = till_id
        self.cashier_id = cashier_id
        self.business_date = business_date
        self.status = status
        self.subtotal = subtotal
        self.discount_total = discount_total
        self.tax_total = tax_total
        self.grand_total = grand_total
        self.offline = offline
        self.synced_at = synced_at


# Transaction Line Model
# Represents the txn_line table


class TransactionLine:

    def __init__(
        self,
        txn_id,
        line_no,
        sku_id,
        qty,
        unit_price,
        line_discount_pct=0,
        tax_rate=18,
        line_total=0
    ):

        if not txn_id:
            raise ValueError("Transaction ID cannot be empty")

        if line_no < 1:
            raise ValueError("Line number must be at least 1")

        if not sku_id or not sku_id.strip():
            raise ValueError("SKU ID cannot be empty")

        if qty < 1:
            raise ValueError("Quantity must be at least 1")

        if unit_price < 0 or line_total < 0:
            raise ValueError("Price and line total cannot be negative")

        if not 0 <= line_discount_pct <= 100:
            raise ValueError("Discount must be between 0 and 100")

        if tax_rate not in [5, 12, 18, 28]:
            raise ValueError("Invalid GST rate")

        self.txn_id = txn_id
        self.line_no = line_no
        self.sku_id = sku_id.strip().upper()
        self.qty = qty
        self.unit_price = unit_price
        self.line_discount_pct = line_discount_pct
        self.tax_rate = tax_rate
        self.line_total = line_total


# Sample execution

if __name__ == "__main__":

    txn = Transaction(
        txn_id="TXN001",
        store_id="S001",
        till_id="T01",
        cashier_id="C101",
        business_date="2026-12-01"
    )

    line = TransactionLine(
        txn_id="TXN001",
        line_no=1,
        sku_id="SKU101",
        qty=2,
        unit_price=10000,
        line_discount_pct=10,
        tax_rate=18,
        line_total=18000
    )

    print("--- Transaction Details ---")
    print("Transaction ID:", txn.txn_id)
    print("Store ID:", txn.store_id)
    print("Till ID:", txn.till_id)
    print("Cashier ID:", txn.cashier_id)
    print("Business Date:", txn.business_date)
    print("Status:", txn.status)

    print("\n--- Transaction Line Details ---")
    print("SKU:", line.sku_id)
    print("Quantity:", line.qty)
    print("Unit Price (paise):", line.unit_price)
    print("Discount:", line.line_discount_pct, "%")
    print("GST Rate:", line.tax_rate, "%")
    print("Line Total (paise):", line.line_total)
