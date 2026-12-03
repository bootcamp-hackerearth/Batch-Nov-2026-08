from datetime import date , datetime, timezone

import uuid
from pos.domain.models import Approval_log, Txn

def void_transaction(
    txn: Txn,
    today: date,
    manager_id:str,
    manager_pin: str,
    reason_code: str,
    manager_pins: dict,

        ):
    
    if not manager_pins or manager_pins.get(manager_id)!= manager_pin:
        raise PermissionError("Manager PIN validation failed")

    if txn.status!="completed":
        raise ValueError("Cannot void non-completed transaction")
    if txn.business_date != today:
        raise ValueError("Cannot void transaction from another day")
    
    txn.status="voided"
    return Approval_log(
        id=str(uuid.uuid4()),
        txn_id=txn.txn_id,
        action="void",
        manager_id=manager_id,
        reason_code=reason_code,
        created_at=datetime.now(timezone.utc),
    )