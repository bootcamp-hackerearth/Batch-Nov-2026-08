from pos.domain.totals import calculate_transaction_totals
from pos.domain.tender import validate_tenders


def create_sale(txn_id, lines, tenders):

    if not lines:
        raise ValueError("Sale must have at least one line")

    if not tenders:
        raise ValueError("Sale must have at least one tender")

    totals = calculate_transaction_totals(lines)

    tender_result = validate_tenders(
        tenders,
        totals["grand_total"]
    )

    sale = {
        "txn_id": txn_id,
        "lines": lines,
        "tenders": tenders,
        "subtotal": totals["subtotal"],
        "discount_total": totals["discount_total"],
        "tax_total": totals["tax_total"],
        "grand_total": totals["grand_total"],
        "change": tender_result["change"],
        "status": "completed"
    }

    return sale