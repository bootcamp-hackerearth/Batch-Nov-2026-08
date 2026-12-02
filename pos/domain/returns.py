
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
