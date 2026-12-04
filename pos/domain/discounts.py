from decimal import Decimal, ROUND_HALF_UP

from pos.domain.models import TransactionLine
from pos.domain.totals import calculate_transaction_totals


MAX_CASHIER_DISCOUNT = Decimal("10")
MAX_TOTAL_DISCOUNT = Decimal("15")


def validate_cashier_discount(discount_pct: Decimal) -> None:
    """
    Validate that a cashier's line discount is between 0% and 10%.
    """

    if discount_pct < Decimal("0"):
        raise ValueError("Discount cannot be negative.")

    if discount_pct > MAX_CASHIER_DISCOUNT:
        raise ValueError("Cashier discount cannot exceed 10%.")


def calculate_line_discount(
    line_amount: int,
    discount_pct: Decimal,
) -> int:
    """
    Calculate a line discount in paise.
    Uses ROUND_HALF_UP for monetary rounding.
    """

    if line_amount < 0:
        raise ValueError("Line amount cannot be negative.")

    validate_cashier_discount(discount_pct)

    discount = (
        Decimal(line_amount)
        * discount_pct
        / Decimal("100")
    )

    return int(
        discount.quantize(
            Decimal("1"),
            rounding=ROUND_HALF_UP,
        )
    )


def validate_discount_approval(
    lines: list[TransactionLine],
    manager_approved: bool = False,
    bill_discount_pct: Decimal = Decimal("0"),
) -> None:
   

    totals = calculate_transaction_totals(
    lines,
    bill_discount_pct=bill_discount_pct,
    )

    approval_required = totals["manager_approval_required"]

    if approval_required and not manager_approved:
        raise ValueError(
            "Manager approval required: line discount exceeds 10% "
            "or total discount exceeds 15%."
        )