
from datetime import date
from typing import Optional

from pos.config import NO_RECEIPT_DAILY_LIMIT_INR


def create_return(
    original_txn_id: str,
    original_lines: list,
    line_no: int,
    qty_returned: int
) -> dict:

    if not original_txn_id:
        raise ValueError("Transaction ID is required")

    if qty_returned <= 0:
        raise ValueError("Return quantity must be greater than zero")

    for line in original_lines:

        if line["line_no"] == line_no:

            if qty_returned > line["qty"]:
                raise ValueError("Return quantity exceeds purchased quantity")

            refund = line["unit_price"] * qty_returned

            return {
                "original_txn_id": original_txn_id,
                "line_no": line_no,
                "qty_returned": qty_returned,
                "refund_amount": refund
            }

    raise ValueError("Line not found")


def create_no_receipt_return(
    mobile: str,
    refund_amount: int,
    daily_total: int,
    manager_pin: Optional[str] = None,
    manager_id: Optional[str] = None
) -> dict:

    if not mobile:
        raise ValueError("Customer mobile number is required")

    if refund_amount <= 0:
        raise ValueError("Refund amount must be positive")

    daily_limit = NO_RECEIPT_DAILY_LIMIT_INR * 100

    if daily_total + refund_amount > daily_limit:
        raise ValueError("Daily return limit exceeded")

    approval = None

    if refund_amount > 100000:

        if not manager_pin or not manager_id:
            raise ValueError("Manager PIN approval required")

        approval = {
            "manager_id": manager_id,
            "action": "no_receipt_return",
            "approved": True
        }

    return {
        "mobile": mobile,
        "refund_amount": refund_amount,
        "approval": approval
    }


def validate_return_window(
    sale_date: date,
    return_date: Optional[date] = None
) -> bool:

    if return_date is None:
        return_date = date.today()

    days = (return_date - sale_date).days

    if days < 0:
        raise ValueError("Return date cannot be before sale date")

    if days > 30:
        raise ValueError("Return period is over 30 days")

    return True
