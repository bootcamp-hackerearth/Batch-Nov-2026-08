from decimal import Decimal

# Product-specific promotion rules.
PRODUCT_PROMOTIONS = {
    "SKU003": {
        "discount_pct": Decimal("10"),
        "reason": "product_promotion",
    }
}

# Bulk purchase promotion.
QUANTITY_PROMOTION_MIN_QTY = 5
QUANTITY_PROMOTION_DISCOUNT_PCT = Decimal("5")
QUANTITY_PROMOTION_REASON = "bulk_purchase"