def validate_tenders(tenders, grand_total):
    """Check that the tenders match the grand total and work out the change.

    tenders: list of Tender objects
    Returns a dict: {"valid": True/False, "error": text or None, "change": paise}
    """
    sum_tenders = 0
    cash_total = 0
    non_cash_total = 0

    for tender in tenders:
        sum_tenders += tender.amount
        if tender.method == "cash":
            cash_total += tender.amount
        else:
            non_cash_total += tender.amount

    if sum_tenders < grand_total:             # not enough money
        return {"valid": False, "error": "tender short", "change": 0}

    cash_due = max(0, grand_total - non_cash_total)    # change is only ever given from cash
    if cash_total > cash_due:
        change = cash_total - cash_due
    else:
        change = 0

    
    if sum_tenders - change != grand_total:                    # match the bill exactly
        return {"valid": False, "error": "tender does not match total", "change": 0}

    return {"valid": True, "error": None, "change": change}