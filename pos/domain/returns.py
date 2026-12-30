
from datetime import date,datetime,timedelta,timezone
import uuid
from pos.config import Config
from pos.domain.exceptions import ApprovalRequiredError,ReturnRuleError
from pos.domain.models import Approval_log,ReturnLine,Txn

def return_with_receipt(orig_txn:Txn,orig_lines:list,old_returns:dict,items:list,return_date:date)->dict:
    if orig_txn.status=="voided":
        raise ReturnRuleError("cant return a voided transaction")
    if not items:
        raise ReturnRuleError("return must include atleast 1 item")
    if return_date>orig_txn.business_date+timedelta(days=30):
        raise ReturnRuleError("beyond 30 day return period")

    line_map={line.line_no:line for line in orig_lines}  #find original line using line number  {line_no: [line]}
    counts=dict(old_returns)  #copy previous return counts  {line_no:qty,...}
    return_id=str(uuid.uuid4())  #generate unique return id
    return_lines=[]

    for item in items:   #[{line_no:qty},{..}]
        if not isinstance(item,dict) or "line_no" not in item or "qty" not in item:
            raise ReturnRuleError("return line needs line_no and qty")
        line_no=item["line_no"]   
        qty=item["qty"]
       
        if qty<1:
            raise ReturnRuleError("return qty must be positive")
        if line_no not in line_map:
            raise ReturnRuleError(f"line {line_no} not in original txn")

        orig=line_map[line_no]   #gets the original line of the product with line_no 
        remaining=orig.qty-counts.get(line_no,0)  #calculate remaining returnable quantity
        if qty>remaining:
            raise ReturnRuleError(f"only {remaining} items can be returned")

        counts[line_no]=counts.get(line_no,0)+qty  #update returned quantity
        refund=round(qty*orig.line_total/orig.qty)  #calculate refund amount
        return_lines.append(ReturnLine(return_id,orig_txn.txn_id,line_no,qty,refund,datetime.now(timezone.utc)))

    all_returned=True
    for line in orig_lines:
        if counts.get(line.line_no,0)<line.qty:
            all_returned=False
            break
    if all_returned:
        orig_txn.status="returned"
    else:
        orig_txn.status="partially_returned"
    #mark bill as fully or partially returned

    return {
        "return_id":return_id,
        "refund_amount":sum(line.refund_amount for line in return_lines),
        "return_lines":return_lines
    }

def return_no_receipt(mobile:str,refund_amount:int,daily_refunded:int=0,manager_id=None,manager_pin=None)->dict:
    mobile=str(mobile or "").strip()
    if not mobile or any(ch not in "0123456789" for ch in mobile) or len(mobile)!=10:
        raise ReturnRuleError("enter a valid 10 digit mobile num")

    mobile="".join(ch for ch in mobile if ch.isdigit())  #keep digits only
   

    if refund_amount<1:
        raise ReturnRuleError("refund amount must be positive")
    if daily_refunded+refund_amount>Config.NO_RECEIPT_DAILY_LIMIT_INR*100:
        raise ApprovalRequiredError("daily 2000 INR no receipt limit exceeded")

    return_id=str(uuid.uuid4())  #generate unique return id
    approval=None

    #refund above 1000 INR needs manager PIN
    if refund_amount>100000:
        if not manager_id or Config.MANAGER_PINS.get(manager_id)!=str(manager_pin):
            raise ApprovalRequiredError("manager pin needed for no receipt return over 1000 INR")
        approval=Approval_log(str(uuid.uuid4()),return_id,"return_no_receipt",manager_id,"no_receipt_above_1000",datetime.now(timezone.utc))

    #no original transaction because customer has no receipt
    line=ReturnLine(return_id,None,1,1,refund_amount,datetime.now(timezone.utc))

    return {
        "return_id":return_id,
        "refund_amount":refund_amount,
        "return_lines":[line],
        "approval_log":approval
    }
