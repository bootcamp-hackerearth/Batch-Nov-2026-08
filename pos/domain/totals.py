
from decimal import Decimal
from pos.domain.models import TransactionLine


VALID_TAX_RATES = {Decimal("5"), Decimal("12"), Decimal("18"), Decimal("28")}


def calculate_line_totals(
    qty: int,
    unit_price: int,
    line_discount_pct: Decimal | int | float = Decimal("0"),
    tax_rate: Decimal | int | float = Decimal("18"),
) -> dict[str, int]:

    disc_pct = Decimal(str(line_discount_pct))
    gst_rate = Decimal(str(tax_rate))

    if qty < 1:
        raise ValueError("qty must be >= 1")

    if unit_price < 0:
        raise ValueError("unit_price cannot be negative")

    if not (Decimal("0") <= disc_pct <= Decimal("100")):
        raise ValueError("line_discount_pct must be between 0 and 100")

    if gst_rate not in VALID_TAX_RATES:
        raise ValueError(f"Invalid tax rate: {gst_rate}")

    gross = qty * unit_price
    discount = round(Decimal(gross) * disc_pct / Decimal("100"))
    line_total = gross - discount
    tax_component = round(
        Decimal(line_total) * gst_rate / (Decimal("100") + gst_rate)
    )

    return {
        "gross": gross,
        "discount": discount,
        "line_total": line_total,
        "tax_component": tax_component,
    }


def calculate_transaction_totals(
    lines: list[TransactionLine | dict] | tuple[TransactionLine | dict, ...],
    cart_discount_pct: Decimal | int | float = Decimal("0"),
) -> dict:

    if not lines:
        raise ValueError("Transaction must have at least one line")

    cart_disc = Decimal(str(cart_discount_pct))

    if not (Decimal("0") <= cart_disc <= Decimal("100")):
        raise ValueError("cart_discount_pct must be between 0 and 100")

    if cart_disc > 15:
        raise ValueError("Cart discount cannot exceed 15%")

    seen_line_nos = set()
    line_summaries = []

    subtotal = 0
    line_discount_total = 0
    post_line_total = 0
    raw_tax_total = 0

    for idx, line in enumerate(lines, start=1):

        if isinstance(line, TransactionLine):
            line_no = line.line_no
            sku_id = line.sku_id
            qty = line.qty
            unit_price = line.unit_price
            disc_pct = line.line_discount_pct
            tax_rate = line.tax_rate

        else:
            line_no = line.get("line_no", idx)
            sku_id = line["sku_id"]
            qty = line["qty"]
            unit_price = line["unit_price"]
            disc_pct = line.get("line_discount_pct", Decimal("0"))
            tax_rate = line.get("tax_rate", Decimal("18"))

        if line_no in seen_line_nos:
            raise ValueError(f"Duplicate line_no: {line_no}")

        seen_line_nos.add(line_no)

        calc = calculate_line_totals(qty, unit_price, disc_pct, tax_rate)

        subtotal += calc["gross"]
        line_discount_total += calc["discount"]
        post_line_total += calc["line_total"]
        raw_tax_total += calc["tax_component"]

        line_summaries.append({
            "line_no": line_no,
            "sku_id": sku_id,
            **calc,
        })

    cart_discount = round(
        Decimal(post_line_total) * cart_disc / Decimal("100")
    )

    discount_total = line_discount_total + cart_discount
    grand_total = subtotal - discount_total

    tax_total = (
        round(Decimal(raw_tax_total) * Decimal(grand_total) / Decimal(post_line_total))
        if cart_disc > 0 and post_line_total > 0
        else raw_tax_total
    )

    return {
        "subtotal": subtotal,
        "discount_total": discount_total,
        "tax_total": tax_total,
        "grand_total": grand_total,
        "lines": tuple(line_summaries),
    }


def format_money(amount_paise: int) -> str:

    if amount_paise < 0:
        raise ValueError("Amount cannot be negative")

    amount_rupees = amount_paise / 100

    return f"₹{amount_rupees:.2f}"
