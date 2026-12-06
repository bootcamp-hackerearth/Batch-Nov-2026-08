from pos.domain.totals import calc_totals


def dedup_batch(batch, existing_ids):
    # max 500 bills allowed per sync
    if len(batch)>500:
        raise ValueError("cannot exceed 500 transactions in one sync batch")

    seen=set(existing_ids)  # copy old synced ids + keep adding new ones
    accepted=[]
    rejected=[]
    duplicates=[]

    for txn in batch:
        txn_id=str(txn.get("txn_id", "")).strip()
        if not txn_id:
            # bill with no txn_id gets rejected
            rejected.append({"txn_id": "", "reason": "missing txn_id"})
            continue

        # skip if we already synced this bill before (stops double entry)
        if txn_id in seen:
            duplicates.append(txn_id)
            continue

        # check if totals match what bill says so broken bills get caught
        try:
            totals=calc_totals(txn["lines"])
            if totals["grand_total"]!=txn["grand_total"]:
                raise ValueError("totals do not match")
        except Exception as err:
            rejected.append({"txn_id": txn_id, "reason": str(err)})
            continue

        seen.add(txn_id)  # save id so same bill twice in 1 batch gets caught too
        accepted.append(txn_id)

    return {"accepted": accepted, "rejected": rejected, "duplicates": duplicates}
