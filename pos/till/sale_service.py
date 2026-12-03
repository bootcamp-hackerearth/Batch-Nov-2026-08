from datetime import date
from typing import Any, Dict, List, Optional
import uuid

from pos.config import Config
from pos.domain.discounts import allow_discount
from pos.domain.models import Approval_log, Tender, Txn, Txn_line
from pos.domain.tenders import validate_tender
from pos.domain.totals import calc_totals


class SalesStore:
    # simple memory store to hold sales before connecting a real db
    def __init__(self) -> None:
        self.transactions: Dict[str, Txn] = {}
        self.lines: Dict[str, List[Txn_line]] = {}
        self.tenders: Dict[str, List[Tender]] = {}
        self.changes: Dict[str, int] = {}
        self.approvals: List[Approval_log] = []

    def create_sale(
        self,
        cashier_id: str,
        lines: List[Txn_line],
        tenders: List[Tender],
        txn_id: Optional[str] = None,
        business_date: Optional[date] = None,
        offline: bool = False,
        manager_id: Optional[str] = None,
        manager_pin: Optional[str] = None,
        reason_code: Optional[str] = None,
        manager_pins: Optional[Dict[str, str]] = None,
    ) -> dict[str, Any]:
        resolved_id = txn_id or str(uuid.uuid4())

        # idempotency check: if same bill sent twice, return old one
        if resolved_id in self.transactions:
            return {
                "txn": self.transactions[resolved_id],
                "change": self.changes.get(resolved_id, 0),
                "approval_log": None,
                "created": False,
            }

        if not lines:
            raise ValueError("sale needs atleast 1 item")
        if not tenders:
            raise ValueError("sale needs atleast 1 tender")

        # step 1: calc totals + check discount limits (F-01, F-02)
        totals = calc_totals(lines)
        approval_log = allow_discount(
            resolved_id,
            bool(totals["needs_manager_approval"]),
            manager_id,
            manager_pin,
            reason_code,
            manager_pins,
        )

        # step 2: check payments cover bill (F-05)
        tender_res = validate_tender(int(totals["grand_total"]), tenders)

        # step 3: save completed transaction
        txn = Txn(
            txn_id=resolved_id,
            store_id=Config.STORE_ID,
            till_id=Config.TILL_ID,
            cashier_id=cashier_id,
            business_date=business_date or date.today(),
            status="completed",
            subtotal=int(totals["subtotal"]),
            discount_total=int(totals["discount_total"]),
            tax_total=int(totals["tax_total"]),
            grand_total=int(totals["grand_total"]),
            offline=offline,
        )

        self.transactions[resolved_id] = txn
        self.lines[resolved_id] = lines
        self.tenders[resolved_id] = tenders
        self.changes[resolved_id] = tender_res["change"]
        if approval_log is not None:
            self.approvals.append(approval_log)

        return {
            "txn": txn,
            "change": tender_res["change"],
            "approval_log": approval_log,
            "created": True,
        }
