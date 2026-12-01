
from pos.domain.models import Tender


def validate_tenders(
    grand_total: int,
    tenders: list[Tender],
) -> dict:
    """
    Validate transaction payments using TDD Section 15.

    All amounts are represented in paise.
    """

    if grand_total < 0:
        raise ValueError("Grand total cannot be negative.")

    sum_tenders = sum(tender.amount for tender in tenders)

    # Reject insufficient payment.
    if sum_tenders < grand_total:
        raise ValueError("tendershort")

    # Separate cash and non-cash payments.
    cash_tender = sum(
        tender.amount
        for tender in tenders
        if tender.method.lower() == "cash"
    )

    non_cash_tenders = sum(
        tender.amount
        for tender in tenders
        if tender.method.lower() != "cash"
    )

    # Calculate the amount of cash actually due.
    cash_due = grand_total - non_cash_tenders

    # Calculate change.
    if cash_tender > cash_due:
        change = cash_tender - cash_due
    else:
        change = 0

    # Final payment validation.
    if sum_tenders - change != grand_total:
        raise ValueError("Invalid tender amount.")

    return {
        "sum_tenders": sum_tenders,
        "cash_due": cash_due,
        "change": change,
        "grand_total": grand_total,
        "valid": True,
    }
