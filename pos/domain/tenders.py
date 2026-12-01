
from collections import defaultdict

from pos.domain.models import Tender


ALLOWED_METHODS = {"cash", "card", "upi", "gift_card"}


def validate_tenders(
    grand_total: int,
    tenders: list[Tender],
    gift_card_balances: dict[str, int] | None = None,
) -> dict:
    """
    Validate POS payments.

    All monetary amounts are represented in paise.

    Card reference: payment gateway token.
    UPI reference: gateway transaction reference.
    Gift card reference: gift card number.
    """

    if grand_total < 0:
        raise ValueError("Grand total cannot be negative.")

    if not tenders and grand_total > 0:
        raise ValueError("At least one tender is required.")

    gift_card_usage = defaultdict(int)

    for tender in tenders:
        method = tender.method.lower().strip()

        if method not in ALLOWED_METHODS:
            raise ValueError("Unsupported payment method.")

        if tender.amount <= 0:
            raise ValueError("Tender amount must be positive.")

        if method in {"card", "upi", "gift_card"}:
            if not tender.reference or not tender.reference.strip():
                raise ValueError(
                    f"{method} payment requires a reference."
                )

        if method == "gift_card":
            gift_card_number = tender.reference.strip()
            gift_card_usage[gift_card_number] += tender.amount

    # Validate gift card balances.
    for card_number, amount_used in gift_card_usage.items():
        if gift_card_balances is None:
            raise ValueError("Gift card balance information is required.")

        if card_number not in gift_card_balances:
            raise ValueError("Gift card not found.")

        if amount_used > gift_card_balances[card_number]:
            raise ValueError("Insufficient gift card balance.")

    sum_tenders = sum(tender.amount for tender in tenders)

    if sum_tenders < grand_total:
        raise ValueError("tendershort")

    cash_tender = sum(
        tender.amount
        for tender in tenders
        if tender.method.lower().strip() == "cash"
    )

    non_cash_tenders = sum(
        tender.amount
        for tender in tenders
        if tender.method.lower().strip() != "cash"
    )

    if non_cash_tenders > grand_total:
        raise ValueError("Non-cash payment cannot exceed grand total.")

    cash_due = grand_total - non_cash_tenders

    change = max(0, cash_tender - cash_due)

    if sum_tenders - change != grand_total:
        raise ValueError("Invalid tender amount.")

    return {
    "sum_tenders": sum_tenders,
    "cash_due": cash_due,
    "change": change,
    "change_given": change,
    "grand_total": grand_total,
    "valid": True,
    }
