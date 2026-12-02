from xml.dom import ValidationErr
from datetime import datetime, timezone
from typing import Dict, Optional
import uuid

from pos.domain.models import Approval_log, VALID_DISCOUNT_REASON

def allow_discount(
    txn_id: str,
    needs_manager_approval:bool, 
    manager_id: Optional[str],
    manager_pin: Optional[str],
    reason_code: Optional[str],
    manager_pins:Dict,

):
    if not needs_manager_approval:
        return None
    if not manager_pin or not manager_id:
        raise PermissionError("need manager id and pin for dicoutn override")

    if not manager_pins.get(manager_id)!=manager_pin:

        raise PermissionError("not valid manager creds")
    if not reason_code or reason_code not in VALID_DISCOUNT_REASON:
        raise ValueError("there must be reason code for dicount override")

    return Approval_log(
        id=str(uuid.uuid4()),
        txn_id=txn_id,
        action= "discount_override",
        manager_id=manager_id,
        reason_code=reason_code,
        created_at=datetime.now()
    )