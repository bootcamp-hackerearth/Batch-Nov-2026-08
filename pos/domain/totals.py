from pos import config


def calculate_line(line):
    """Work out the numbers for ONE line."""
    gross = line.qty * line.unit_price
    discount = round(gross * line.line_discount_pct / 100)
    line_total = gross - discount
    tax_component = round(line_total * line.tax_rate / (100 + line.tax_rate))
    return gross, discount, line_total, tax_component


def calculate_totals(lines):
    """Add up all the lines to get the totals for the whole sale."""
    subtotal = 0
    discount_total = 0
    grand_total = 0
    tax_total = 0
    requires_approval = False

    for line in lines:
        gross, discount, line_total, tax_component = calculate_line(line)

        subtotal += gross
        discount_total += discount
        grand_total += line_total
        tax_total += tax_component

        if line.line_discount_pct > config.LINE_DISCOUNT_LIMIT_PCT:
            requires_approval = True

    if discount_total > subtotal * config.TOTAL_DISCOUNT_LIMIT_PCT / 100:
        requires_approval = True

    return {
        "subtotal": subtotal,
        "discount_total": discount_total,
        "tax_total": tax_total,
        "grand_total": grand_total,
        "requires_approval": requires_approval,
    }