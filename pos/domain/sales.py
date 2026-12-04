
def void_transaction(txn, manager_id, business_date):

    if txn.status != "completed":
        raise ValueError("Only completed transactions can be voided")

    if txn.business_date != business_date:
        raise ValueError("Transaction can only be voided on the same business day")

    if not manager_id:
        raise ValueError("Manager approval required")

    txn.status = "voided"

    return {
        "txn_id": txn.txn_id,
        "status": txn.status,
        "manager_id": manager_id,
        "message": "Transaction voided successfully"
    }


def complete_sale(txn, tenders):

    if txn.status != "open":
        raise ValueError("Only open transactions can be completed")

    if not tenders:
        raise ValueError("At least one tender is required")

    tender_total = 0

    for tender in tenders:
        tender_total += tender.amount

    if tender_total != txn.grand_total:
        raise ValueError("Tender total must exactly match grand total")

    txn.status = "completed"

    return {
        "txn_id": txn.txn_id,
        "status": txn.status,
        "grand_total": txn.grand_total,
        "tender_total": tender_total
    }
