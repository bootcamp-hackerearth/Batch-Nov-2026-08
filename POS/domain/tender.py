
def validate_tenders(tenders, grand_total, gift_card_balances=None):

    allowed_methods = {"cash", "card", "upi", "gift_card"}

    if not isinstance(grand_total, int) or isinstance(grand_total, bool):
        raise ValueError("Grand total must be an integer in paise")

    if grand_total <= 0:
        raise ValueError("Grand total must be greater than zero")

    if not tenders:
        raise ValueError("At least one tender is required")

    if gift_card_balances is None:
        gift_card_balances = {}

    total_tenders = 0
    non_cash_tenders = 0
    cash_tenders = 0

    for tender in tenders:
        method = tender.method
        amount = tender.amount
        reference = tender.reference
        gateway_token = tender.gateway_token

        if method not in allowed_methods:
            raise ValueError("Invalid tender method")

        if isinstance(amount, bool) or not isinstance(amount, int):
            raise ValueError("Tender amount must be an integer in paise")

        if amount <= 0:
            raise ValueError("Tender amount must be greater than zero")

        if method == "card" and ( not gateway_token or not gateway_token.strip()):
            raise ValueError("Card gateway token is required")

        if method in {"upi", "gift_card"} and not reference:
            raise ValueError("Payment reference is required")
        

        if method == "gift_card":
            balance = gift_card_balances.get(reference, 0)

            if isinstance(balance, bool) or not isinstance(balance, int):
                raise ValueError("Gift card balance must be an integer in paise")

            if amount > balance:
                raise ValueError("Insufficient gift card balance")

        total_tenders += amount

        if method == "cash":
            cash_tenders += amount
        else:
            non_cash_tenders += amount

    if total_tenders < grand_total:
        raise ValueError("tender short")

    cash_due = grand_total - non_cash_tenders

    if cash_tenders > cash_due:
        change = cash_tenders - cash_due
    else:
        change = 0

    if total_tenders - change != grand_total:
        raise ValueError("tender mismatch")

    return {
        "total_tenders": total_tenders,
        "change": change,
        "grand_total": grand_total
    }
