from multiprocessing.sharedctypes import Value
from datetime import date, timezone, timedelta, datetime

from pos.domain.models import Txn, Txn_line,ReturnLine
from typing import List, Dict

import uuid



def process_return_with_receipt(
    original_txn: Txn, 
    original_lines: List[Txn_line],
    already_returned: Dict[int,int],
    requested_items: List[dict],
    returndate: date,
    ):
    # if the original transaction is voided
    if original_txn.status=="voided":
        raise ValueError("cannot return a voided transaction")
    #if requested item is empty
    if not requested_items:
        raise ValueError("Return must include 1 item atleast")
    #if return date is beyond return period
    if returndate> original_txn.business_date+ timedelta(days=30):
        raise ValueError("beyond return period")

    #actual product line number from txn_lines 
    lines_by_itemno_on_txn_list={line.line_no:line  for line in original_lines}
    #create uuid or return transaction 
    return_id=str(uuid.uuid4())
    #return_lines holds the return linme objects as list
    return_lines: List[ReturnLine] = []
    #projected keeps track of return qty including already returned items
    projected=dict(already_returned)

    for item in requested_items: #processing each item from requested_items
        line_no=item['line_no']
        qty=item['qty']

        if qty<1:
            raise ValueError("return qty must be positive")
        if line_no not in lines_by_itemno_on_txn_list:
            raise ValueError(f"item {line_no} not in original txn")
        
        origi=lines_by_itemno_on_txn_list[line_no] #original line object on txn_list object of that particular product
        already=projected.get(line_no,0) #already returned qty for this line
        if qty>origi.qty-already:  #checking qty against remaining returnable quantity(irginal bought qty- already returned qty)
            raise ValueError(f"cannot return {qty} for line {line_no} which has only {origi.qty-already} remaining returnable quantity")
        
        projected[line_no]= already+qty
        #calculating the refund amount of the item- qty_returning * original product amount / original qty
        refund_amount=round(qty*origi.line_total/origi.qty,2) # calculating refund amount for this line

        #returning the requested items object finallyyyyyyy
        return_lines.append(
            ReturnLine(
                return_id=return_id,
                original_txn_id=original_txn.txn_id,
                line_no=line_no,
                qty_returned=qty,
                refund_amount=refund_amount,
                created_at=datetime.now()
                
            )
        )

        #Checking if all items are returned or not
        fully_returned=all(projected.get(l.line_no,0)>=l.qty for l in original_lines)
        #updating the original txn status if fully returned or partially
        original_txn.status="returned" if fully_returned else "partially returned"


        #returning the return lines and refund amount
        return {
            "return_id" : return_id,
            "refund_amount": sum(r.refund_amount for r in return_lines),
            "return_lines": return_lines
        }
