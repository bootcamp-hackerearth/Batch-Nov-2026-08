# pos/till/offline_sale.py
# Complete a sale while offline (F-06).
from pos.domain.sales import create_sale


def complete_offline_sale(queue, txn_id, store_id, till_id, cashier_id,
                          business_date, lines, tenders, now=None):
    # 1. offline limit: refuse card/UPI once the limit is reached
    message = queue.check_tenders(tenders, now)
    if message:
        return {"valid": False, "error": message, "transaction": None}

    # 2. normal sale checks
    result = create_sale(txn_id, store_id, till_id, cashier_id, business_date,
                         lines, tenders, offline=True)
    if not result["valid"]:
        return result

    # 3. save in the queue, in a plain form that can be sent as JSON later
    payload = dict(vars(result["transaction"]))
    payload["lines"] = [vars(line) for line in lines]
    payload["tenders"] = [vars(tender) for tender in tenders]
    queue.add(txn_id, payload, now)
    return result