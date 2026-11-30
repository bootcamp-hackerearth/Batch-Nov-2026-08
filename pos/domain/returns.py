from pos.domain.models import ReturnLine
from pos.domain.totals import calculate_line

RETURN_WINDOW_DAYS = 30  


def create_return(original_txn, original_lines, already_returned,
                  return_request, return_date, return_id):
    """Check a return against the original sale and work out the refund.

    original_lines: the TransactionLine objects of the sale
    already_returned: dict of line_no -> quantity already returned, e.g. {1: 1}
    return_request: list like [{"line_no": 1, "qty": 2}]
    return_date / original_txn.business_date: datetime.date objects
    """
    if (return_date - original_txn.business_date).days > RETURN_WINDOW_DAYS:
        return {"valid": False, "error": "older than 30 days", "return_lines": []}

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