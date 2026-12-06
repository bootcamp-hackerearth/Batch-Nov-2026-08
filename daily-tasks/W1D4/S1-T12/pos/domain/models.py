from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP
from typing import Optional
from uuid import UUID, uuid4

VALID_STATUSES = {"open", "completed", "voided", "partially_returned", "returned"}
VALID_TAX_RATES = {5, 12, 18, 28}


def _money(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


@dataclass
class TransactionLine:
    """Models table 'txn_line' (Lines of a transaction) from TDD Section 13."""

    txn_id: UUID
    line_no: int
    sku_id: str
    qty: int
    unit_price: Decimal
    line_discount_pct: Decimal = Decimal("0.00")
    tax_rate: int = 18
    line_total: Decimal = field(init=False)
    discount_reason: str | None = None

    def __post_init__(self) -> None:
        if self.line_no < 1:
            raise ValueError("line_no must start at 1.")
        if not self.sku_id or not self.sku_id.strip():
            raise ValueError("sku_id cannot be empty.")
        if self.qty < 1:
            raise ValueError("qty must be 1 or more.")
        if self.tax_rate not in VALID_TAX_RATES:
            raise ValueError(f"tax_rate must be one of {sorted(VALID_TAX_RATES)}.")

        self.sku_id = self.sku_id.strip().upper()
        self.unit_price = _money(Decimal(str(self.unit_price)))
        self.line_discount_pct = _money(Decimal(str(self.line_discount_pct)))

        if not (Decimal("0.00") <= self.line_discount_pct <= Decimal("100.00")):
            raise ValueError("line_discount_pct must be between 0 and 100.")

        gross = self.unit_price * self.qty
        discount = _money(gross * self.line_discount_pct / Decimal("100"))
        self.line_total = _money(gross - discount)

    @property
    def gross_amount(self) -> Decimal:
        return _money(self.unit_price * self.qty)

    @property
    def discount_amount(self) -> Decimal:
        return _money(self.gross_amount - self.line_total)

    @property
    def tax_component(self) -> Decimal:
        return _money(self.line_total * Decimal(self.tax_rate) / Decimal(100 + self.tax_rate))


@dataclass
class Transaction:
    """Models table 'txn' (Transaction header) from TDD Section 13."""

    store_id: str
    till_id: str
    cashier_id: str
    business_date: date
    txn_id: UUID = field(default_factory=uuid4)
    status: str = "open"
    subtotal: Decimal = Decimal("0.00")
    discount_total: Decimal = Decimal("0.00")
    tax_total: Decimal = Decimal("0.00")
    grand_total: Decimal = Decimal("0.00")
    offline: bool = False
    synced_at: Optional[datetime] = None
    lines: list[TransactionLine] = field(default_factory=list)

    def __post_init__(self) -> None:
        if self.status not in VALID_STATUSES:
            raise ValueError(f"Invalid status '{self.status}'. Must be one of {sorted(VALID_STATUSES)}.")
        self.store_id = self.store_id.strip().upper()
        self.till_id = self.till_id.strip().upper()
        self.cashier_id = self.cashier_id.strip()
        if self.lines:
            self.recalculate_totals()

    def add_line(
        self,
        sku_id: str,
        qty: int,
        unit_price: Decimal | float | str,
        line_discount_pct: Decimal | float | str = "0.00",
        tax_rate: int = 18,
    ) -> TransactionLine:
        line = TransactionLine(
            txn_id=self.txn_id,
            line_no=len(self.lines) + 1,
            sku_id=sku_id,
            qty=qty,
            unit_price=Decimal(str(unit_price)),
            line_discount_pct=Decimal(str(line_discount_pct)),
            tax_rate=tax_rate,
        )
        self.lines.append(line)
        self.recalculate_totals()
        return line

    def recalculate_totals(self) -> None:
        subtotal = Decimal("0.00")
        discount_total = Decimal("0.00")
        tax_total = Decimal("0.00")
        grand_total = Decimal("0.00")

        for ln in self.lines:
            subtotal += ln.gross_amount
            discount_total += ln.discount_amount
            tax_total += ln.tax_component
            grand_total += ln.line_total

        self.subtotal = _money(subtotal)
        self.discount_total = _money(discount_total)
        self.tax_total = _money(tax_total)
        self.grand_total = _money(grand_total)

    def format_receipt(self) -> str:
        output = [
            f"Store: {self.store_id} | Till: {self.till_id} | Cashier: {self.cashier_id}",
            f"Txn ID: {self.txn_id} | Date: {self.business_date} | Status: {self.status}",
            "-" * 66,
            f"{'#':<3} {'SKU':<12} {'Qty':>4} {'Unit Price':>11} {'Disc %':>7} {'Line Total':>12}",
            "-" * 66,
        ]
        for ln in self.lines:
            output.append(
                f"{ln.line_no:<3} {ln.sku_id:<12} {ln.qty:>4} "
                f"{ln.unit_price:>11.2f} {ln.line_discount_pct:>6.2f}% {ln.line_total:>12.2f}"
            )
        output.extend(
            [
                "-" * 66,
                f"{'Subtotal':<50}: INR {self.subtotal:>10.2f}",
                f"{'Discount Total':<50}: INR {self.discount_total:>10.2f}",
                f"{'Tax Total (GST)':<50}: INR {self.tax_total:>10.2f}",
                f"{'Grand Total':<50}: INR {self.grand_total:>10.2f}",
            ]
        )
        return "\n".join(output)


if __name__ == "__main__":
    # Sample verification matching Test Case T-01
    sample_txn = Transaction(
        store_id="s001",
        till_id="t01",
        cashier_id="C101",
        business_date=date(2026, 12, 1),
        status="completed",
    )
    sample_txn.add_line(sku_id=" sku-1180 ", qty=2, unit_price="1180.00", line_discount_pct="10", tax_rate=18)
    print(sample_txn.format_receipt())
