# Void a completed sale (F-09, T-08).
import uuid
from pos.domain.models import ApprovalLog


def void_sale(txn, today, manager_id=None, manager_pin=None, reason_code=None):
    """Check a void request.

    txn: the Transaction to void
    today: the current business date (same type as txn.business_date)
    """
    if not manager_id or not manager_pin:
        return {"valid": False, "error": "manager required",
                "status": txn.status, "approval": None}

    if txn.status != "completed":
        return {"valid": False, "error": "only a completed sale can be voided",
                "status": txn.status, "approval": None}

    if txn.business_date != today:
        return {"valid": False, "error": "not the same business day",
                "status": txn.status, "approval": None}

    approval = ApprovalLog(str(uuid.uuid4()), txn.txn_id, "void",
                           manager_id, reason_code)
    return {"valid": True, "error": None, "status": "voided", "approval": approval}