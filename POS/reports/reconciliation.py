
def reconcile_till(transactions, refunds, tenders,
                   till_id, business_date):

    # Completed transactions for this till and date
    completed_transactions = [
        txn for txn in transactions
        if txn["till_id"] == till_id
        and txn["business_date"] == business_date
        and txn["status"] == "completed"
    ]

    transaction_ids = {
        txn["txn_id"] for txn in completed_transactions
    }

    # Total completed sales
    total_sales = sum(
        txn["grand_total"]
        for txn in completed_transactions
    )

    # Refunds for these transactions on this business date
    total_refunds = sum(
        refund["refund_amount"]
        for refund in refunds
        if refund["original_txn_id"] in transaction_ids
        and refund["created_at"].date() == business_date
    )

    # Tender amounts belonging to these transactions
    relevant_tenders = [
        tender for tender in tenders
        if tender["txn_id"] in transaction_ids
    ]

    total_tenders = sum(
        tender["amount"] for tender in relevant_tenders
    )

    # Change is stored in the sale transaction
    total_change = sum(
        txn.get("change", 0)
        for txn in completed_transactions
    )

    expected_sales = total_sales - total_refunds

    actual_collections = total_tenders - total_change

    difference = expected_sales - actual_collections

    result = {
        "till_id": till_id,
        "business_date": business_date,
        "total_sales": total_sales,
        "total_refunds": total_refunds,
        "expected_sales": expected_sales,
        "total_tenders": total_tenders,
        "total_change": total_change,
        "actual_collections": actual_collections,
        "difference": difference,
        "status": "PASSED" if difference == 0 else "EXCEPTION"
    }

    return result
