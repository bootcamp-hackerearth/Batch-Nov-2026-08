
def calculate_transaction_totals(lines):
    subtotal = 0
    discount_total = 0
    tax_total = 0
    grand_total = 0

    for line in lines:
        gross = line.qty * line.unit_price

        discount = round(
            gross * line.line_discount_pct / 100
        )

        line_total = gross - discount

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
