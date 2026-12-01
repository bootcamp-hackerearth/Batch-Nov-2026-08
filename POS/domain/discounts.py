VALID_REASONS = {
    "price_match",
    "damaged",
    "loyalty_goodwill",
    "other"
}


def validate_discount(lines, manager_id=None, reason_code=None,
                      manager_approved=False):

    subtotal = 0
    discount_total = 0
    approval_needed = False

    for line in lines:
        gross = line.qty * line.unit_price
        discount = round(gross * line.line_discount_pct / 100)

        subtotal += gross
        discount_total += discount

        if line.line_discount_pct > 10:
            approval_needed = True

    if discount_total > subtotal * 15 / 100:
        approval_needed = True

    if approval_needed:
        if not manager_approved:
            raise ValueError("Manager approval required")

        if not manager_id:
            raise ValueError("Manager ID is required")

        if reason_code not in VALID_REASONS:
            raise ValueError("Invalid discount reason")

    return {
        "subtotal": subtotal,
        "discount_total": discount_total,
        "approval_needed": approval_needed
    }