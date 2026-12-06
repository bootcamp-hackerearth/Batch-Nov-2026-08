from collections import defaultdict

from pos.promotions.promotion_rules import (
    PRODUCT_PROMOTIONS,
    QUANTITY_PROMOTION_MIN_QTY,
    QUANTITY_PROMOTION_DISCOUNT_PCT,
    QUANTITY_PROMOTION_REASON,
)


def apply_automatic_promotions(lines):
    """Apply the best eligible automatic promotion to each product line."""

    # Calculate total quantity of each SKU in the transaction.
    sku_quantities = defaultdict(int)

    for line in lines:
        sku_quantities[line.sku_id] += line.qty

    for line in lines:
        eligible_promotions = []

        # Check product-specific promotion.
        product_offer = PRODUCT_PROMOTIONS.get(line.sku_id)

        if product_offer:
            eligible_promotions.append(
                (
                    product_offer["discount_pct"],
                    product_offer["reason"],
                )
            )

        # Check quantity-based promotion.
        if sku_quantities[line.sku_id] >= QUANTITY_PROMOTION_MIN_QTY:
            eligible_promotions.append(
                (
                    QUANTITY_PROMOTION_DISCOUNT_PCT,
                    QUANTITY_PROMOTION_REASON,
                )
            )

        # Select the highest eligible discount.
        if eligible_promotions:
            discount_pct, reason = max(
                eligible_promotions,
                key=lambda offer: offer[0],
            )

            line.line_discount_pct = discount_pct
            line.discount_reason = reason

        else:
            line.line_discount_pct = 0
            line.discount_reason = None

    return lines