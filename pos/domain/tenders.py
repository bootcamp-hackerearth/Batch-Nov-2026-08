
from pos.domain.models import Tender

class Payment:
    def process(self):
        return "Payment processed"


class Cash(Payment):
    def process(self):
        return "Cash payment processed"


class Card(Payment):
    def process(self):
        return "Card payment processed"


class UPI(Payment):
    def process(self):
        return "UPI payment processed"


def validate_tenders(grand_total, tenders, gift_card_balances=None):

    if not tenders:
        raise ValueError("At least one tender is required")

    # Sort tenders by sequence number without modifying the original list
    sorted_tenders = sorted(tenders, key=lambda t: t.seq)

    total = sum(tender.amount for tender in sorted_tenders)

    if total < grand_total:
        raise ValueError("Tender short")

    gift_card_usage = {}

    cash = 0
    non_cash = 0

    for tender in sorted_tenders:

        method = tender.method.lower()

        if method not in ["cash", "card", "upi", "gift_card"]:
            raise ValueError("Invalid payment method")

        if tender.amount <= 0:
            raise ValueError("Amount must be positive")

        if method == "cash":
            cash += tender.amount
        else:
            non_cash += tender.amount

        if method == "card":
            if not tender.reference:
                raise ValueError("Card payment gateway token required")

            if tender.reference.isdigit() and len(tender.reference) >= 13:
                raise ValueError("Full card number is not allowed")

            if tender.reference.startswith("CVV"):
                raise ValueError("CVV data cannot be stored")

        if method == "upi":
            if not tender.reference:
                raise ValueError("UPI reference required")

        if method == "gift_card":
            if not tender.reference:
                raise ValueError("Gift card number required")

            if tender.reference not in gift_card_usage:
                gift_card_usage[tender.reference] = 0

            gift_card_usage[tender.reference] += tender.amount

    # Check gift card balance
    for card in gift_card_usage:

        if gift_card_balances is None:
            raise ValueError("Gift card balance required")

        if card not in gift_card_balances:
            raise ValueError("Gift card not found")

        if gift_card_usage[card] > gift_card_balances[card]:
            raise ValueError("Insufficient gift card balance")

    if non_cash > grand_total:
        raise ValueError("Non-cash payment cannot exceed total")

    cash_due = grand_total - non_cash

    change = 0

    if cash > cash_due:
        change = cash - cash_due

    return {
        "total": total,
        "cash_due": cash_due,
        "change": change,
        "valid": True,
        "sorted_tenders": sorted_tenders,
    }
