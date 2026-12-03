from datetime import datetime, timezone
from typing import Dict, Optional
import uuid

from pos.domain.exceptions import ApprovalRequiredError
from pos.domain.models import Approval_log, VALID_DISCOUNT_REASON


def allow_discount(
    txn_id: str,
    needs_manager_approval: bool,
    manager_id: Optional[str] = None,
    manager_pin: Optional[str] = None,
    reason_code: Optional[str] = None,
    manager_pins: Optional[Dict[str, str]] = None,
) -> Optional[Approval_log]:
    # if discount is within cashier limit, no manager needed
    if not needs_manager_approval:
        return None

    if not manager_pin or not manager_id:
        raise ApprovalRequiredError("need manager id and pin for discount override")

    if not manager_pins or manager_pins.get(manager_id) != manager_pin:
        raise ApprovalRequiredError("not valid manager creds")

    if not reason_code or reason_code not in VALID_DISCOUNT_REASON:
        raise ValueError("need proper reason code for discount override")

    # save proof that manager allowed this discount
    return Approval_log(
        id=str(uuid.uuid4()),
        txn_id=txn_id,
        action="discount_override",
        manager_id=manager_id,
        reason_code=reason_code,
        created_at=datetime.now(timezone.utc),
    )
