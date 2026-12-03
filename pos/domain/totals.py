from typing import Any, List
from pos.config import Config
from pos.domain.models import Txn_line


def calc_totals(
    lines: List[Txn_line],
    line_discount_limit_pct: int = Config.LINE_DISCOUNT_LIMIT_PCT,
    total_discount_limit_pct: int = Config.TOTAL_DISCOUNT_LIMIT_PCT,
) -> dict[str, Any]:
    # cant make a bill with 0 items
    if not lines:
        raise ValueError("need atleast 1 item to make a bill")

    subtotal = 0
    discount_total = 0
    grand_total = 0
    tax_total = 0
    needs_manager_approval = False

    # loop through every item on the bill and do the math in paise
    for line in lines:
        gross = line.qty * line.unit_price
        discount = round(gross * line.line_discount_pct / 100)
        line_total = gross - discount
        # gst is already inside unit_price so pull out tax like this
        tax_component = round(line_total * line.tax_rate / (line.tax_rate + 100))

        line.line_total = line_total

        # if any item discount > 10%, manager pin needed
        if line.line_discount_pct > line_discount_limit_pct:
            needs_manager_approval = True

        subtotal += gross
        discount_total += discount
        tax_total += tax_component
        grand_total += line_total

    # if total discount > 15% of subtotal, manager pin needed
    if discount_total * 100 > total_discount_limit_pct * subtotal:
        needs_manager_approval = True

    return {
        "subtotal": subtotal,
        "discount_total": discount_total,
        "tax_total": tax_total,
        "grand_total": grand_total,
        "needs_manager_approval": needs_manager_approval,
    }
