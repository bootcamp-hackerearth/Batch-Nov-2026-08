from datetime import datetime, timezone
import uuid

from pos.config import Config
from pos.domain.exceptions import ApprovalRequiredError, ReturnRuleError
from pos.domain.models import Approval_log


def void_sale(txn, today, manager_id, manager_pin, reason_code):
    if Config.MANAGER_PINS.get(manager_id)!=str(manager_pin):
        raise ApprovalRequiredError("wrong manager pin, cant void")

    if txn.status!="completed":   #only possible on completed txns
        raise ReturnRuleError("only completed bills can be voided")
    if txn.business_date!=today:   #should be same day
        raise ReturnRuleError("cant void transaction from another day")

    reason=str(reason_code).strip() if reason_code else ""
    if not reason:
        raise ValueError("need a reason code")

    log=Approval_log(       #save proof of which manager voided it
        id=str(uuid.uuid4()),
        txn_id=txn.txn_id,
        action="void",
        manager_id=manager_id,
        reason_code=reason,
        created_at=datetime.now(timezone.utc),
    )
    txn.status="voided"  #change bill status to voided
    return log
