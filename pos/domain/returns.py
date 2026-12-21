from datetime import date, datetime, timedelta, timezone
import uuid

from pos.config import Config
from pos.domain.exceptions import ApprovalRequiredError, ReturnRuleError
from pos.domain.models import Approval_log, ReturnLine, Txn, to_whole


def clean_mobile(mobile)-> str:
    #keep digits only so same num cant use spacing to skip daily limit
    raw=str(mobile or "").strip()
    if not raw or any(ch not in "0123456789 +-()" for ch in raw):
        raise ReturnRuleError("enter a valid 10 digit mobile num")
    digits="".join(ch for ch in raw if ch.isdigit())  #strip spaces/+91 etc
    if len(digits)==12 and digits.startswith("91"):
        digits=digits[2:]
    if len(digits)!=10:
        raise ReturnRuleError("enter a valid 10 digit mobile num")
    return digits


def return_with_receipt(
    orig_txn: Txn,
    orig_lines: list,
    old_returns: dict,
    items: list,
    return_date: date,
)-> dict:
    #cant return voided bill
    if orig_txn.status=="voided":
        raise ReturnRuleError("cant return a voided transaction")
    if not items:
        raise ReturnRuleError("return must include atleast 1 item")
    #blocked if more than 30 days since bill date
    if return_date>orig_txn.business_date+timedelta(days=30):
        raise ReturnRuleError("beyond 30 day return period")

    line_map={line.line_no: line for line in orig_lines}  #find line fast using line_no
    return_id=str(uuid.uuid4())
    return_lines=[]
    counts=dict(old_returns)  #copy old counts so original dict stays safe

    for item in items:
        #get the lineno and qty from returning items dictionary
        if not isinstance(item, dict) or "line_no" not in item or "qty" not in item:
            raise ReturnRuleError("return line needs line_no and qty")
        try:
            line_no=to_whole(item["line_no"])
            qty=to_whole(item["qty"])
        except (TypeError, ValueError, OverflowError):
            raise ReturnRuleError("line_no and qty must be whole numbers")
        if qty<1:
            raise ReturnRuleError("return qty must be positive")
        if line_no not in line_map:
            raise ReturnRuleError(f"line {line_no} not in original txn")

        orig=line_map[line_no]
        already=counts.get(line_no, 0)  #how many already returned earlier
        if qty>orig.qty-already:
            raise ReturnRuleError(f"cant return {qty}, only {orig.qty-already} remaining returnable quantity")

        counts[line_no]=already+qty
        #refund amt based on how many units came back
        refund=round(qty*orig.line_total/orig.qty)
        return_lines.append(
            ReturnLine(return_id, orig_txn.txn_id, line_no, qty, refund, datetime.now(timezone.utc))
        )

    #mark full bill returned if nothing left to return
    all_returned=all(counts.get(line.line_no, 0)>=line.qty for line in orig_lines)
    orig_txn.status="returned" if all_returned else "partially_returned"

    return {
        "return_id": return_id,
        "refund_amount": sum(r.refund_amount for r in return_lines),
        "return_lines": return_lines,
    }


def return_no_receipt(
    mobile: str,
    refund_amount: int,
    daily_refunded: int=0,
    manager_id=None,
    manager_pin=None,
)-> dict:
    #no reciept return -> need 10 digit phn, max 2000/day, >1000 needs manager pin
    mobile=clean_mobile(mobile)
    if refund_amount<1:
        raise ReturnRuleError("refund amount must be positive")
    #check old + today refund <= 2000 INR (in paise)
    if daily_refunded+refund_amount>Config.NO_RECEIPT_DAILY_LIMIT_INR*100:
        raise ApprovalRequiredError("daily 2000 INR no receipt limit exceeded")

    approval=None
    return_id=str(uuid.uuid4())

    #1000 INR = 100_000 paise, >1000 needs pin
    if refund_amount>100_000:
        if not manager_id or Config.MANAGER_PINS.get(manager_id)!=str(manager_pin):
            raise ApprovalRequiredError("manager pin needed for no receipt return over 1000 INR")
        approval=Approval_log(
            str(uuid.uuid4()), return_id, "return_no_receipt",
            manager_id, "no_receipt_above_1000", datetime.now(timezone.utc),
        )

    #original_txn_id is None bcz customer has no reciept
    line=ReturnLine(return_id, None, 1, 1, refund_amount, datetime.now(timezone.utc))
    return {"return_id": return_id, "refund_amount": refund_amount, "return_lines": [line], "approval_log": approval}
