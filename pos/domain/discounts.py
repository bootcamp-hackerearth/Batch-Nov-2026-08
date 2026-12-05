import uuid
from pos.domain.models import ApprovalLog
from pos.domain.rules import ensure_line_discounts, ensure_total_discount
from pos.exceptions import LineDiscountLimitExceeded, TotalDiscountLimitExceeded

REASON_CODES = ("price_match", "damaged", "loyalty_goodwill", "other")


def check_discounts(txn_id, lines, manager_id=None, manager_pin=None, reason_code=None):
    try:
        ensure_line_discounts(lines)     # R-01
        ensure_total_discount(lines)     # R-02
    except (LineDiscountLimitExceeded, TotalDiscountLimitExceeded) as error:
        # over a limit: allowed only with a manager and a valid reason code
        if not manager_id or not manager_pin:
            return {"allowed": False, "error": "manager approval required",
                    "detail": str(error), "approval": None}
        if reason_code not in REASON_CODES:
            return {"allowed": False, "error": "invalid reason code",
                    "detail": str(error), "approval": None}
        approval = ApprovalLog(str(uuid.uuid4()), txn_id, "discount_override",
                               manager_id, reason_code)
        return {"allowed": True, "error": None, "approval": approval}

    return {"allowed": True, "error": None, "approval": None}