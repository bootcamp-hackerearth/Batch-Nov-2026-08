
# def validate_tenders(tenders, grand_total):

#     sum_tenders = sum(tender.amount for tender in tenders)

#     if sum_tenders < grand_total:
#         raise ValueError("tender short")

#     non_cash_tenders = sum(
#         tender.amount
#         for tender in tenders
#         if tender.method != "cash"
#     )

#     cash_tenders = sum(
#         tender.amount
#         for tender in tenders
#         if tender.method == "cash"
#     )

#     cash_due = grand_total - non_cash_tenders

#     if cash_tenders > cash_due:
#         change = cash_tenders - cash_due
#     else:
#         change = 0

#     if sum_tenders - change != grand_total:
#         raise ValueError("tender mismatch")

#     return {
#         "total_tenders": sum_tenders,
#         "change": change,
#         "grand_total": grand_total
#     }

def validate_tenders(tenders, grand_total, gift_card_balances=None):

    allowed_methods = {"cash", "card", "upi", "gift_card"}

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

        if method not in allowed_methods:
            raise ValueError("Invalid tender method")

        if amount <= 0:
            raise ValueError("Tender amount must be greater than zero")

        if method in {"card", "upi", "gift_card"} and not reference:
            raise ValueError("Payment reference is required")

        if method == "gift_card":
            balance = gift_card_balances.get(reference, 0)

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