from datetime import date, datetime
from typing import Callable

from pos.domain.models import Transaction, ApprovalLog


def void_transaction(
    transaction: Transaction,
    current_business_date: date,
    manager_id: str,
    manager_pin: str,
    approval_log_id: int,
    reason_code: str,
    verify_manager: Callable[[str, str], bool],
) -> ApprovalLog:
    """
    Void a completed transaction on the same business day.

    Manager authorization is mandatory.
    Records the void operation in ApprovalLog.
    """

    # Check transaction status.
    if transaction.status != "completed":
        raise ValueError(
            "Only completed transactions can be voided."
        )

    # Check business date.
    if current_business_date != transaction.business_date:
        raise ValueError(
            "Transaction can only be voided on the same business day."
        )

    # Validate manager details.
    if not manager_id.strip():
        raise ValueError("Manager ID is required.")

    if not manager_pin.strip():
        raise ValueError("Manager PIN is required.")

    # Validate reason.
    if not reason_code.strip():
        raise ValueError("Void reason is required.")

    # Verify manager credentials.
    if not verify_manager(manager_id, manager_pin):
        raise ValueError("Invalid manager credentials.")

    # Update transaction status.
    transaction.status = "voided"

    # Record the approval for audit purposes.
    approval_log = ApprovalLog(
        id=approval_log_id,
        txn_id=transaction.txn_id,
        action="void",
        manager_id=manager_id,
        reason_code=reason_code,
        created_at=datetime.now(),
    )

    return approval_log