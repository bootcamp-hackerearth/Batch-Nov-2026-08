from decimal import Decimal, ROUND_HALF_UP

from pos.domain.models import TransactionLine


def round_paise(value: Decimal) -> int:
    """Round a monetary calculation to the nearest paise."""
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def calculate_transaction_totals(
    lines: list[TransactionLine],
    bill_discount_pct: Decimal = Decimal("0"),
) -> dict:
    """
    Calculate transaction totals using integer paise.

    Line discounts are calculated first.
    Bill discount is then applied across the discounted lines.
    """

    if bill_discount_pct < Decimal("0") or bill_discount_pct > Decimal("100"):
        raise ValueError("Bill discount must be between 0% and 100%.")

    subtotal = 0
    line_discount_total = 0

    line_results = []

    # Calculate original subtotal and line discounts.
    for line in lines:
        if line.qty <= 0:
            raise ValueError("Quantity must be positive.")

        if line.unit_price < 0:
            raise ValueError("Unit price cannot be negative.")

        if line.line_discount_pct < Decimal("0") or line.line_discount_pct > Decimal("100"):
            raise ValueError("Line discount must be between 0% and 100%.")

        gross = line.qty * line.unit_price

        discount = round_paise(
            Decimal(gross)
            * line.line_discount_pct
            / Decimal("100")
        )

        line_total = gross - discount

        subtotal += gross
        line_discount_total += discount

        line_results.append({
            "line_no": line.line_no,
            "gross": gross,
            "discount": discount,
            "line_total": line_total,
            "bill_discount": 0,
            "tax_component": 0,
        })

    # Calculate bill-level discount against original subtotal.
    bill_discount_total = round_paise(
        Decimal(subtotal)
        * bill_discount_pct
        / Decimal("100")
    )

    # Allocate bill discount proportionally across line totals.
    remaining_bill_discount = bill_discount_total
    remaining_line_total = sum(
        item["line_total"] for item in line_results
    )

    for index, item in enumerate(line_results):
        original_line_total = item["line_total"]

        if index == len(line_results) - 1:
            allocated_discount = remaining_bill_discount
        elif remaining_line_total > 0:
            allocated_discount = round_paise(
                Decimal(remaining_bill_discount)
                * Decimal(original_line_total)
                / Decimal(remaining_line_total)
            )
        else:
            allocated_discount = 0

        allocated_discount = min(
            allocated_discount,
            original_line_total,
        )

        item["bill_discount"] = allocated_discount
        item["line_total"] = original_line_total - allocated_discount

        remaining_bill_discount -= allocated_discount
        remaining_line_total -= original_line_total

    # Calculate tax after both discounts.
    tax_total = 0
    grand_total = 0

    for line, item in zip(lines, line_results):
        adjusted_line_total = item["line_total"]

        if line.tax_rate < Decimal("0"):
            raise ValueError("Tax rate cannot be negative.")

        if line.tax_rate + Decimal("100") == 0:
            raise ValueError("Invalid tax rate.")

        tax_component = round_paise(
            Decimal(adjusted_line_total)
            * line.tax_rate
            / (Decimal("100") + line.tax_rate)
        )

        item["tax_component"] = tax_component

        tax_total += tax_component
        grand_total += adjusted_line_total

    discount_total = line_discount_total + bill_discount_total

    # R-01: Any individual line discount above 10% requires approval.
    line_approval_required = any(
        line.line_discount_pct > Decimal("10")
        for line in lines
    )

    # R-02: Combined discount above 15% of original subtotal requires approval.
    total_approval_required = (
        subtotal > 0
        and discount_total * 100 > subtotal * 15
    )

    manager_approval_required = (
        line_approval_required or total_approval_required
    )

    return {
        "subtotal": subtotal,
        "line_discount_total": line_discount_total,
        "bill_discount_total": bill_discount_total,
        "discount_total": discount_total,
        "tax_total": tax_total,
        "grand_total": grand_total,
        "manager_approval_required": manager_approval_required,
        "line_results": line_results,
    }