
from decimal import Decimal, ROUND_HALF_UP


MAX_CASHIER_DISCOUNT = Decimal("10")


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
