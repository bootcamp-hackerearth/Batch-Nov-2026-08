from datetime import datetime, timezone
import uuid

from pos.config import Config
from pos.domain.exceptions import ApprovalRequiredError
from pos.domain.models import Approval_log, VALID_DISCOUNT_REASON


def allow_discount(
    txn_id: str,
    needs_approval: bool,
    manager_id=None,
    manager_pin=None,
    reason_code=None,
):
    # if cashier stayed under 10%/15% no pin needed
    if not needs_approval:
        return None

    # err if pin or manager id empty
    if not manager_pin or not manager_id:
        raise ApprovalRequiredError("need manager id and pin for discount override")

    # check pin matches config
    if Config.MANAGER_PINS.get(manager_id)!=manager_pin:
        raise ApprovalRequiredError("not valid manager creds")

    # reason code must be valid
    if not reason_code or reason_code not in VALID_DISCOUNT_REASON:
        raise ValueError("need proper reason code for discount override")

    # save proof of who allowed extra disocunt
    return Approval_log(
        id=str(uuid.uuid4()),  # random unique id
        txn_id=txn_id,
        action="discount_override",
        manager_id=manager_id,
        reason_code=reason_code,
        created_at=datetime.now(timezone.utc),
    )
