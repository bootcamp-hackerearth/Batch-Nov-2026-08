
def calculate_transaction_totals(lines):
    if not lines:
        raise ValueError("At least one transaction line is required")

    subtotal = 0
    discount_total = 0
    tax_total = 0
    grand_total = 0

    for line in lines:
        # Validate quantity
        if isinstance(line.qty, bool) or not isinstance(line.qty, int):
            raise ValueError("Quantity must be an integer")

        if line.qty <= 0:
            raise ValueError("Quantity must be greater than zero")

        # Validate unit price (integer paise)
        if isinstance(line.unit_price, bool) or not isinstance(line.unit_price, int):
            raise ValueError("Unit price must be an integer in paise")

        if line.unit_price < 0:
            raise ValueError("Unit price cannot be negative")

        if not 0 <= line.line_discount_pct <= 100:
            raise ValueError("Invalid discount percentage")

        if line.tax_rate < 0:
            raise ValueError("Tax rate cannot be negative")

        # All monetary calculations are in paise
        gross = line.qty * line.unit_price

        discount = round(
            gross * line.line_discount_pct / 100
        )

        line_total = gross - discount

        # Extract tax from the tax-inclusive line total
        tax_component = round(
            line_total * line.tax_rate / (100 + line.tax_rate)
        )

        subtotal += gross
        discount_total += discount
        tax_total += tax_component
        grand_total += line_total

    return {
        "subtotal": subtotal,
        "discount_total": discount_total,
        "tax_total": tax_total,
        "grand_total": grand_total
    }
