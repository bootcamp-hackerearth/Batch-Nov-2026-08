from datetime import date
import uuid

from pos.config import Config
from pos.domain.discounts import allow_discount
from pos.domain.models import Txn
from pos.domain.tenders import validate_tender
from pos.domain.totals import calc_totals


class SalesStore:
    # keeping bills in dict rn before adding real db
    def __init__(self):
        self.transactions={}  # txn_id -> Txn bill obj
        self.changes={}  # txn_id -> cash change in paise

    def create_sale(
        self,
        cashier_id,
        lines,
        tenders,
        txn_id=None,
        business_date=None,
        offline=False,
        manager_id=None,
        manager_pin=None,
        reason_code=None,
    ):
        bill_id=txn_id or str(uuid.uuid4())  # use passed txn_id or make random uuid

        # if till retried same txn_id jsut give back old bill (no duplicate)
        if bill_id in self.transactions:
            return {
                "txn": self.transactions[bill_id],
                "change": self.changes.get(bill_id, 0),
                "approval_log": None,
                "created": False,
            }

        totals=calc_totals(lines)  # get subtotal, disc, gst, grand total (also checks empty lines)
        approval=allow_discount(  # ask manager pin if disc >10%/15%
            bill_id, totals["needs_approval"],
            manager_id, manager_pin, reason_code,
        )
        pay_info=validate_tender(totals["grand_total"], tenders)  # check paid enough & calc change

        # build completed bill obj
        txn=Txn(
            txn_id=bill_id,
            store_id=Config.STORE_ID,
            till_id=Config.TILL_ID,
            cashier_id=cashier_id,
            business_date=business_date or date.today(),
            status="completed",
            subtotal=totals["subtotal"],
            discount_total=totals["discount_total"],
            tax_total=totals["tax_total"],
            grand_total=totals["grand_total"],
            offline=offline,
        )

        # save bill and cash change
        self.transactions[bill_id]=txn
        self.changes[bill_id]=pay_info["change"]

        return {"txn": txn, "change": pay_info["change"], "approval_log": approval, "created": True}
