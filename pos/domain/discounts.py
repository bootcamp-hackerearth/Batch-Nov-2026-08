import uuid
from pos.domain.models import ApprovalLog
from pos.domain.totals import calculate_totals

REASON_CODES = ("price_match", "damaged", "loyalty_goodwill", "other")


def check_discounts(txn_id, lines, manager_id=None, manager_pin=None, reason_code=None):
    """Decide if the discounts on a sale are allowed."""
    # no approval needed when discounts are within the cashier limits
    if not calculate_totals(lines)["requires_approval"]:
        return {"allowed": True, "error": None, "approval": None}

    if not manager_id or not manager_pin:
        return {"allowed": False, "error": "manager approval required", "approval": None}

    if reason_code not in REASON_CODES:
        return {"allowed": False, "error": "invalid reason code", "approval": None}

    approval = ApprovalLog(str(uuid.uuid4()), txn_id, "discount_override",
                           manager_id, reason_code)
    return {"allowed": True, "error": None, "approval": approval}