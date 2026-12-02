
from decimal import Decimal, ROUND_HALF_UP
from pos.config import LINE_DISCOUNT_LIMIT_PCT


def validate_cashier_discount(discount_pct):
    discount_pct = Decimal(str(discount_pct))

    if discount_pct < 0:
        raise ValueError("Discount cannot be negative")

    if discount_pct > LINE_DISCOUNT_LIMIT_PCT:
        raise ValueError("Cashier discount cannot exceed 10%")

    return True


def calculate_line_discount(line_amount, discount_pct):
    if line_amount < 0:
        raise ValueError("Line amount cannot be negative")

    discount_pct = Decimal(str(discount_pct))
    validate_cashier_discount(discount_pct)

    discount = Decimal(line_amount) * discount_pct / Decimal("100")

    return int(discount.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
