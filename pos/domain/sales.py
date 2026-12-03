from pos.domain.models import Transaction
from pos.domain.totals import calculate_totals
from pos.domain.tenders import validate_tenders
from pos.domain.discounts import check_discounts
from pos.domain.money import is_paise

def create_sale(txn_id, store_id, till_id, cashier_id, business_date,
                lines, tenders, offline=False, gift_card_balance=None, manager_id=None, manager_pin=None, reason_code=None):
    """Build a completed sale, or return an error."""
    if len(lines) < 1:
        return {"valid": False, "error": "a sale needs at least one line", "transaction": None}
    if len(tenders) < 1:
        return {"valid": False, "error": "a sale needs at least one tender", "transaction": None}
    for line in lines:
        if line.qty < 1:
            return {"valid": False, "error": "qty must be 1 or more", "transaction": None}
        if not is_paise(line.unit_price):
            return {"valid": False, "error": "unit_price must be whole paise (integer)", "transaction": None}

    totals = calculate_totals(lines)

    discount = check_discounts(txn_id, lines, manager_id, manager_pin, reason_code)
    if not discount["allowed"]:
        return {"valid": False, "error": discount["error"], "transaction": None}

    check = validate_tenders(tenders, totals["grand_total"], gift_card_balance)
    if not check["valid"]:
        return {"valid": False, "error": check["error"], "transaction": None}

    txn = Transaction(txn_id, store_id, till_id, cashier_id, business_date,
                      status="completed",
                      subtotal=totals["subtotal"],
                      discount_total=totals["discount_total"],
                      tax_total=totals["tax_total"],
                      grand_total=totals["grand_total"],
                      offline=offline)
    return {"valid": True, "error": None, "transaction": txn, "approval": discount["approval"]}