
from datetime import date
from pos.domain.models import ApprovalLog


def void_transaction(
    transaction,
    void_date: date,
    manager_id: str,
    reason_code: str
):
    if transaction.status != "completed":
        raise ValueError("Only completed transactions can be voided")

    if void_date != transaction.business_date:
        raise ValueError("Transaction can only be voided on the same business day")

    if not manager_id or not manager_id.strip():
        raise ValueError("Manager ID is required")

    if reason_code not in {"price_match", "damaged", "loyalty_goodwill", "other"}:
        raise ValueError("Invalid void reason")

    transaction.status = "voided"

    approval = ApprovalLog(
        id=f"VOID-{transaction.txn_id}",
        txn_id=transaction.txn_id,
        action="void",
        manager_id=manager_id,
        reason_code=reason_code
    )

    return {
        "transaction": transaction,
        "approval": approval,
        "status": "voided"
    }
