
def reconcile_end_of_day(
    transactions,
    tenders,
    receipt_returns,
    no_receipt_returns,
):
    """Reconcile completed transactions by till and business date."""

    transaction_map = {
        transaction.txn_id: transaction
        for transaction in transactions
        if transaction.status in (
    "completed",
    "partially_returned",
    "returned",
     )
    }

    summaries = {}

    # Initialize totals for each till and business date.
    for transaction in transaction_map.values():
        key = (transaction.till_id, transaction.business_date) #tuple usage

        if key not in summaries:
            summaries[key] = {
                "sales_total": 0,
                "refund_total": 0,
                "tender_total": 0,
                "change_given": 0,
            }

        summaries[key]["sales_total"] += transaction.grand_total
        summaries[key]["change_given"] += getattr(
    transaction,
    "change_given",
    0
   )

    # Add tender amounts.
    for tender in tenders:
        transaction = transaction_map.get(tender.txn_id)

        if transaction is not None:
            key = (transaction.till_id, transaction.business_date)
            summaries[key]["tender_total"] += tender.amount

    # Add receipt-based refunds.
    for return_line in receipt_returns:
        transaction = transaction_map.get(return_line.original_txn_id)

        if transaction is not None:
            key = (transaction.till_id, transaction.business_date)
            summaries[key]["refund_total"] += return_line.refund_amount

    # Add no-receipt refunds.
    for return_item in no_receipt_returns:
        if return_item.till_id is None or return_item.business_date is None:
            raise ValueError(
                "No-receipt return must have till ID and business date."
            )

        key = (return_item.till_id, return_item.business_date)

        if key not in summaries:
            summaries[key] = {
                "sales_total": 0,
                "refund_total": 0,
                "tender_total": 0,
                "change_given": 0,
            }

        summaries[key]["refund_total"] += return_item.refund_amount

    # Calculate net sales and net tenders.
    results = []

    for (till_id, business_date), totals in summaries.items():

        net_sales = totals["sales_total"] - totals["refund_total"]

        net_tenders = (
            totals["tender_total"]
            - totals["change_given"]
            - totals["refund_total"]
        )

        difference = net_sales - net_tenders

        results.append({
            "till_id": till_id,
            "business_date": business_date,
            **totals,
            "net_sales": net_sales,
            "net_tenders": net_tenders,
            "difference": difference,
            "balanced": difference == 0,
        })

    return results

