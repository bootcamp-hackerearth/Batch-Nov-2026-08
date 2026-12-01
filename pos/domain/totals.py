
from decimal import Decimal, ROUND_HALF_UP

from pos.domain.models import TransactionLine


def round_paise(value: Decimal) -> int:
    """Round a monetary calculation to the nearest paise."""
    return int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def calculate_transaction_totals(
    lines: list[TransactionLine],
) -> dict:
    """
    Calculate transaction totals using TDD Section 15.

    All monetary amounts are represented in paise.
    """

    subtotal = 0
    discount_total = 0
    tax_total = 0
    grand_total = 0

    line_results = []
    manager_approval_required = False

    for line in lines:

        gross = line.qty * line.unit_price

        discount = round_paise(
            Decimal(gross) * line.line_discount_pct / Decimal("100")
        )

        line_total = gross - discount

        tax_component = round_paise(
            Decimal(line_total)
            * line.tax_rate
            / (Decimal("100") + line.tax_rate)
        )

        subtotal += gross
        discount_total += discount
        tax_total += tax_component
        grand_total += line_total

        if line.line_discount_pct > Decimal("10"):
            manager_approval_required = True

        line_results.append({
            "line_no": line.line_no,
            "gross": gross,
            "discount": discount,
            "line_total": line_total,
            "tax_component": tax_component,
        })

    # Check whether total discount exceeds 15% of subtotal.
    if subtotal > 0 and discount_total * 100 > subtotal * 15:
        manager_approval_required = True

    return {
        "subtotal": subtotal,
        "discount_total": discount_total,
        "tax_total": tax_total,
        "grand_total": grand_total,
        "manager_approval_required": manager_approval_required,
        "line_results": line_results,
    }
