from typing import List
from dataclasses import dataclass

from typing import Sequence
from pos.config import Config
from pos.domain.models import Txn_line

def calculate_transaction_totals(
    lines:List[Txn_line],
    line_discount_limit_pct =Config.LINE_DISCOUNT_LIMIT_PCT,   #getting values from config file
    total_discount_limit_pct=Config.TOTAL_DISCOUNT_LIMIT_PCT
):
    if not lines:  # there shoudl  be atleast one line
        raise ValueError("Transaction must have at least one product purchased")
    
    subtotal =0 
    discount_total=0
    grand_total=0
    tax_total=0

    needs_manager_approval = False

    for line in lines:
        gross =line.qty * line.unit_price
        discount =round(gross * line.line_discount_limit_pct /100 )
        line_total =gross - discount
        tax_component= round(line_total*line.tax_rate/(line.tax_rate+100))

        line.line_total=line_total
        
        if line.line_discount_pct> line_discount_limit_pct:
            needs_manager_approval=True

        subtotal += gross
        discount_total += discount
        tax_total +=tax_component
        grand_total+= line_total

    if discount_total*100 > total_discount_limit_pct*subtotal:
        needs_manager_approval=True

    
    return {
        "subtotal":subtotal,
        "discount_total":discount_total,
        "tax_total":tax_total,
        "grand_total":grand_total,
        "needs_manager_approval":needs_manager_approval
    }


        
        