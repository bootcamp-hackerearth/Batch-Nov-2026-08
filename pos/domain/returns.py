
from pos.config import NO_RECEIPT_DAILY_LIMIT_INR

def create_return(original_txn_id, original_lines, line_no, qty_returned):

    if original_txn_id == "":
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

def create_no_receipt_return(mobile, refund_amount, daily_total,
                             manager_pin=None, manager_id=None):

    if not mobile:
        raise ValueError("Customer mobile number is required")

    if refund_amount <= 0:
        raise ValueError("Refund amount must be positive")

    daily_limit = NO_RECEIPT_DAILY_LIMIT_INR * 100

    if daily_total + refund_amount > daily_limit:
        raise ValueError("Daily return limit exceeded")

    approval = None

    if refund_amount > 100000:

        if manager_pin != "1234" or not manager_id:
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