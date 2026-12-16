import uuid
from pos import config
from pos.domain.models import ReturnLine, ApprovalLog
from pos.domain.totals import calculate_line
from pos.domain.rules import RETURN_WINDOW_DAYS, ensure_return_window
from pos.exceptions import ReturnWindowExpired

NO_RECEIPT_APPROVAL_INR = 1000

def create_return(original_txn, original_lines, already_returned,
                  return_request, return_date, return_id):
    """Check a return against the original sale and work out the refund.

    original_lines: the TransactionLine objects of the sale
    already_returned: dict of line_no -> quantity already returned, e.g. {1: 1}
    return_request: list like [{"line_no": 1, "qty": 2}]
    return_date / original_txn.business_date: datetime.date objects
    """
    try:
        ensure_return_window(original_txn.business_date, return_date)   # R-03
    except ReturnWindowExpired as error:
        return {"valid": False, "error": "older than 30 days",
                "detail": str(error), "return_lines": []}

    if len(return_request) < 1:
        return {"valid": False, "error": "no lines to return", "return_lines": []}

    lines_by_no = {line.line_no: line for line in original_lines}
    return_lines = []

    for item in return_request:
        line = lines_by_no.get(item["line_no"])
        if line is None:
            return {"valid": False, "error": "line not found", "return_lines": []}

        if item["qty"] < 1:
            return {"valid": False, "error": "qty must be 1 or more", "return_lines": []}

        available = line.qty - already_returned.get(item["line_no"], 0)
        if item["qty"] > available:
            return {"valid": False, "error": "quantity exceeds sold", "return_lines": []}

        line_total = calculate_line(line)[2]
        refund = round(line_total * item["qty"] / line.qty)
        return_lines.append(ReturnLine(return_id, original_txn.txn_id,
                                       item["line_no"], item["qty"], refund))

    return {"valid": True, "error": None, "return_lines": return_lines}


def create_return_no_receipt(mobile, lines, returned_today, return_id,
                             manager_id=None, manager_pin=None):
    """Check a return without receipt and work out the refund (paise).

    lines: TransactionLine objects, where qty is the quantity being returned
           and unit_price is today's price (line_discount_pct = 0)
    returned_today: what this mobile number has already returned today
    """
    if not mobile:
        return {"valid": False, "error": "mobile number required",
                "refund_amount": 0, "return_lines": [], "approval": None}

    if len(lines) < 1:
        return {"valid": False, "error": "no lines to return",
                "refund_amount": 0, "return_lines": [], "approval": None}

    return_lines = []
    refund_amount = 0
    for line in lines:
        if line.qty < 1:
            return {"valid": False, "error": "qty must be 1 or more",
                    "refund_amount": 0, "return_lines": [], "approval": None}
        refund = calculate_line(line)[2]          # line_total
        return_lines.append(ReturnLine(return_id, None, line.line_no,
                                       line.qty, refund))
        refund_amount += refund

    daily_limit = config.NO_RECEIPT_DAILY_LIMIT_INR * 100
    if returned_today + refund_amount > daily_limit:
        return {"valid": False, "error": "daily limit reached",
                "refund_amount": 0, "return_lines": [], "approval": None}

    approval = None
    if refund_amount > NO_RECEIPT_APPROVAL_INR * 100:
        if not manager_id or not manager_pin:
            return {"valid": False, "error": "manager approval required",
                    "refund_amount": 0, "return_lines": [], "approval": None}
        approval = ApprovalLog(str(uuid.uuid4()), return_id, "return_no_receipt",
                               manager_id)

    return {"valid": True, "error": None, "refund_amount": refund_amount,
            "return_lines": return_lines, "approval": approval}

def status_after_return(original_lines, already_returned, return_lines):
    """The sale's new status after a return: partially_returned, or returned (TDD section 16)."""
    returned = dict(already_returned)
    for item in return_lines:
        returned[item.line_no] = returned.get(item.line_no, 0) + item.qty_returned
    if all(returned.get(line.line_no, 0) >= line.qty for line in original_lines):
        return "returned"
    return "partially_returned"