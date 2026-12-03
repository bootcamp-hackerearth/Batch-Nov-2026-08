def reconcile_day(transactions, refunds, tenders, change):
    completed_sales = 0

    for txn in transactions:
        if txn.status == "completed":
            completed_sales += txn.grand_total

    total_refunds = sum(refunds)
    expected_amount = completed_sales - total_refunds

    total_tenders = sum(tender.amount for tender in tenders)
    actual_amount = total_tenders - change

    difference = expected_amount - actual_amount

    return {
        "completed_sales": completed_sales,
        "total_refunds": total_refunds,
        "expected_amount": expected_amount,
        "actual_amount": actual_amount,
        "difference": difference,
        "matched": difference == 0
    }