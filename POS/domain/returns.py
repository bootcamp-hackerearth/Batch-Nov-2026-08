from datetime import datetime, date


def create_return(original_txn, return_lines, previous_returns,
                  return_date):

    sale_date = original_txn["business_date"]

    if (return_date - sale_date).days > 30:
        raise ValueError("Return period exceeded")

    if return_date < sale_date:
        raise ValueError("Invalid return date")

    returned_quantities = {}

    for item in previous_returns:
        line_no = item["line_no"]
        returned_quantities[line_no] = (
            returned_quantities.get(line_no, 0)
            + item["qty_returned"]
        )

    accepted_lines = []

    for item in return_lines:
        line_no = item["line_no"]
        qty = item["qty"]

        if qty < 1:
            raise ValueError("Return quantity must be at least 1")

        original_line = next(
            (line for line in original_txn["lines"]
             if line.line_no == line_no),
            None
        )

        if original_line is None:
            raise ValueError("Invalid original transaction line")

        already_returned = returned_quantities.get(line_no, 0)
        remaining_qty = original_line.qty - already_returned

        if qty > remaining_qty:
            raise ValueError("Return quantity exceeds remaining sold quantity")

        accepted_lines.append({
            "line_no": line_no,
            "qty_returned": qty
        })

        returned_quantities[line_no] = already_returned + qty

    return {
        "original_txn_id": original_txn["txn_id"],
        "lines": accepted_lines,
        "status": "return_created"
    }



def create_no_receipt_return(
    mobile,
    return_amount,
    return_date,
    daily_returns,
    manager_approved=False
):
    if not mobile or not mobile.strip():
        raise ValueError("Customer mobile number is required")

    mobile = mobile.strip()

    if not isinstance(return_amount, int) or isinstance(return_amount, bool):
        raise ValueError("Return amount must be an integer in paise")

    if return_amount <= 0:
        raise ValueError("Return amount must be greater than zero")

    if isinstance(return_date, datetime):
        return_date = return_date.date()

    daily_total = 0

    for item in daily_returns:
        item_date = item["date"]

        if isinstance(item_date, datetime):
            item_date = item_date.date()

        if (
            item["mobile"].strip() == mobile
            and item_date == return_date
        ):
            daily_total += item["amount"]

    # Maximum ₹2,000 per mobile number per calendar day
    if daily_total + return_amount > 200000:
        raise ValueError("Daily return limit of 2000 INR exceeded")

    # Manager approval required above ₹1,000
    if return_amount > 100000 and not manager_approved:
        raise ValueError("Manager approval required")

    return {
        "mobile": mobile,
        "refund_amount": return_amount,
        "status": "return_created"
    }


# def create_no_receipt_return(mobile, return_amount, return_date, daily_returns, manager_approved=False):

#     if not mobile or not mobile.strip():
#         raise ValueError("Customer mobile number is required")

#     if return_amount <= 0:
#         raise ValueError("Return amount must be greater than zero")

#     daily_total = sum(
#         item["amount"]
#         for item in daily_returns
#         if item["mobile"] == mobile
#         and item["date"] == return_date
#     )

#     if daily_total + return_amount > 200000:
#         raise ValueError("Daily return limit of 2000 INR exceeded")

#     if return_amount > 100000 and not manager_approved:
#         raise ValueError("Manager approval required")

#     return {
#         "mobile": mobile,
#         "refund_amount": return_amount,
#         "status": "return_created"
#     }