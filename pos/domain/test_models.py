from datetime import date
from decimal import Decimal

from pos.domain.models import Transaction, TransactionLine


transaction = Transaction(
    txn_id="TXN001",
    store_id="S001",
    till_id="T01",
    cashier_id="C001",
    business_date=date(2026, 12, 1),
    status="completed",
    subtotal=236000,
    discount_total=23600,
    tax_total=32400,
    grand_total=212400,
    offline=False
)

line = TransactionLine(
    txn_id="TXN001",
    line_no=1,
    sku_id="SKU001",
    qty=2,
    unit_price=118000,
    line_discount_pct=Decimal("10"),
    tax_rate=Decimal("18"),
    line_total=212400
)

print("Transaction Details:")
print(transaction)

print("\nTransaction Line Details:")
print(line)