
def reconcile_day(transactions, refunds, tenders, change):

    completed_sales = 0
    completed_ids = []

    for txn in transactions:
        if txn.status == "completed":
            completed_sales += txn.grand_total

            if hasattr(txn, "txn_id"):
                completed_ids.append(txn.txn_id)

    total_refunds = sum(refunds)

    expected_amount = completed_sales - total_refunds

    total_tenders = 0

    for tender in tenders:
        if hasattr(tender, "txn_id"):
            if tender.txn_id in completed_ids:
                total_tenders += tender.amount
        else:
            total_tenders += tender.amount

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
