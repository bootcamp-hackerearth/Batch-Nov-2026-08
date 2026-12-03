from datetime import date, datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
import uuid

from pos.domain.exceptions import ApprovalRequiredError, ReturnRuleError
from pos.domain.models import Approval_log, ReturnLine, Txn, Txn_line


def return_with_receipt(
    original_txn: Txn,
    original_lines: List[Txn_line],
    already_returned: Dict[int, int],
    requested_items: List[Dict[str, int]],
    return_date: date,
) -> dict[str, Any]:
    # cant return a voided bill
    if original_txn.status == "voided":
        raise ReturnRuleError("cant return a voided transaction")
    if not requested_items:
        raise ReturnRuleError("return must include atleast 1 item")
    # check 30 day return window (R-03)
    if return_date > original_txn.business_date + timedelta(days=30):
        raise ReturnRuleError("beyond 30 day return period")

    # map line_no -> original Txn_line for quick lookup
    lines_by_no = {line.line_no: line for line in original_lines}
    return_id = str(uuid.uuid4())
    return_lines: List[ReturnLine] = []
    projected = dict(already_returned)

    for item in requested_items:
        line_no = item["line_no"]
        qty = item["qty"]

        if qty < 1:
            raise ReturnRuleError("return qty must be positive")
        if line_no not in lines_by_no:
            raise ReturnRuleError(f"line {line_no} not in original txn")

        orig = lines_by_no[line_no]
        already = projected.get(line_no, 0)
        # cant return more than what they bought minus already returned (T-04)
        if qty > orig.qty - already:
            raise ReturnRuleError(f"cant return {qty}, only {orig.qty - already} remaining returnable quantity")

        projected[line_no] = already + qty
        # keep money in integer paise (R-06)
        refund_amount = round(qty * orig.line_total / orig.qty)

        return_lines.append(
            ReturnLine(
                return_id=return_id,
                original_txn_id=original_txn.txn_id,
                line_no=line_no,
                qty_returned=qty,
                refund_amount=refund_amount,
                created_at=datetime.now(timezone.utc),
            )
        )

    # update original txn status if all lines fully returned or partial
    fully_returned = all(projected.get(line.line_no, 0) >= line.qty for line in original_lines)
    original_txn.status = "returned" if fully_returned else "partially_returned"

    return {
        "return_id": return_id,
        "refund_amount": sum(r.refund_amount for r in return_lines),
        "return_lines": return_lines,
    }


def return_no_receipt(
    mobile: str,
    refund_amount: int,
    daily_refunded_for_mobile: int = 0,
    manager_id: Optional[str] = None,
    manager_pin: Optional[str] = None,
    manager_pins: Optional[Dict[str, str]] = None,
) -> dict[str, Any]:
    # need customer 10 digit mobile for no receipt returns (F-04)
    digits = "".join(ch for ch in (mobile or "") if ch.isdigit())
    if len(digits) < 10:
        raise ReturnRuleError("enter a valid 10 digit mobile num")
    if refund_amount < 1:
        raise ReturnRuleError("refund amount must be positive")

    # R-04: max 2000 INR (200000 paise) per mobile per day
    if daily_refunded_for_mobile + refund_amount > 200_000:
        raise ApprovalRequiredError("daily 2000 INR no receipt limit exceeded")

    approval_log: Optional[Approval_log] = None
    return_id = str(uuid.uuid4())

    # R-04: above 1000 INR (100000 paise) needs manager pin (T-05)
    if refund_amount > 100_000:
        if not manager_pins or not manager_id or manager_pins.get(manager_id) != manager_pin:
            raise ApprovalRequiredError("manager pin needed for no receipt return over 1000 INR")
        approval_log = Approval_log(
            id=str(uuid.uuid4()),
            txn_id=return_id,
            action="return_no_receipt",
            manager_id=manager_id,
            reason_code="no_receipt_above_1000",
            created_at=datetime.now(timezone.utc),
        )

    line = ReturnLine(
        return_id=return_id,
        original_txn_id=None,
        line_no=1,
        qty_returned=1,
        refund_amount=refund_amount,
        created_at=datetime.now(timezone.utc),
    )

    return {
        "return_id": return_id,
        "refund_amount": refund_amount,
        "return_lines": [line],
        "approval_log": approval_log,
    }
