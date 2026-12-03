from datetime import date, datetime, timezone
from typing import Dict
import uuid

from pos.domain.exceptions import ApprovalRequiredError, ReturnRuleError
from pos.domain.models import Approval_log, Txn


def void_sale(
    txn: Txn,
    today: date,
    manager_id: str,
    manager_pin: str,
    reason_code: str,
    manager_pins: Dict[str, str],
) -> Approval_log:
    # only manager can void a bill (F-09)
    if not manager_pins or manager_pins.get(manager_id) != manager_pin:
        raise ApprovalRequiredError("wrong manager pin, cant void")

    if txn.status != "completed":
        raise ReturnRuleError("only completed bills can be voided")
    # cant void yesterday or older bills (T-08)
    if txn.business_date != today:
        raise ReturnRuleError("cant void transaction from another day")

    txn.status = "voided"
    return Approval_log(
        id=str(uuid.uuid4()),
        txn_id=txn.txn_id,
        action="void",
        manager_id=manager_id,
        reason_code=reason_code,
        created_at=datetime.now(timezone.utc),
    )
