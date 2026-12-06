from pos.config import Config


def calc_totals(
    lines: list,
    line_limit: int=Config.LINE_DISCOUNT_LIMIT_PCT,
    total_limit: int=Config.TOTAL_DISCOUNT_LIMIT_PCT,
    )->dict:
    #cant make bill with 0 items
    if not lines:
        raise ValueError("need atleast 1 item to make a bill")

    #store total values in paise
    subtotal=0
    discount_total=0
    grand_total=0
    tax_total=0
    needs_approval=False

    #add up each item in paise
    for line in lines:
        gross=line.qty*line.unit_price  #total before discount
        discount=round(gross*line.line_discount_pct/100)  #discount amt for this item
        line_total=gross-discount  #amt customer pays for this row
        #gst already inside price so pull tax amt out
        tax=round(line_total*line.tax_rate/(line.tax_rate+100))

        #save line_total on line obj so returns can use it later
        line.line_total=line_total

        #1 item > 10% needs pin
        if line.line_discount_pct>line_limit:
            needs_approval=True

        subtotal+=gross
        discount_total+=discount
        tax_total+=tax
        grand_total+=line_total

    #whole bill > 15% also needs manager (*100 so no float math)
    if discount_total*100>total_limit*subtotal:
        needs_approval=True

    return {
        "subtotal": subtotal,
        "discount_total": discount_total,
        "tax_total": tax_total,
        "grand_total": grand_total,
        "needs_approval": needs_approval,
    }
