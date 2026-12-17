from datetime import date, datetime, timezone

from flask import Blueprint, jsonify, request

from pos.central.helpers import save_approval
from pos.central.models import TenderModel, TxnLineModel, TxnModel, db
from pos.config import Config
from pos.domain.discounts import allow_discount
from pos.domain.models import Txn_line, to_paise
from pos.domain.tenders import make_tender, validate_tender
from pos.domain.totals import calc_totals

sync_bp=Blueprint("sync", __name__, url_prefix="/api/v1")


@sync_bp.route("/sync", methods=["POST"])
def sync_api():
    data=request.get_json() or {}
    txns=data.get("transactions",[])
    if not isinstance(txns, list) or len(txns)>500:
        raise ValueError("invalid transactions format")

    accepted=[]
    duplicates=[]
    rejected=[]
    seen=set()

    # one bad bill should not stop the rest of the batch
    for t in txns:
        txn_id=str(t.get("txn_id", "")).strip()
        if not txn_id:
            rejected.append({"txn_id": "", "reason": "missing txn_id"})
            continue

        if txn_id in seen or db.session.get(TxnModel, txn_id):
            duplicates.append(txn_id)
            continue

        try:
            line_objs=[]
            for i, item in enumerate(t.get("lines", []), 1):
                line_objs.append(Txn_line(
                    txn_id=txn_id,
                    line_no=item.get("line_no", i),
                    sku_id=item["sku_id"],
                    qty=int(item["qty"]),
                    unit_price=to_paise(float(item["unit_price"])),
                    line_discount_pct=float(item.get("line_discount_pct", 0)),
                    tax_rate=int(item.get("tax_rate", 18)),
                ))

            totals=calc_totals(line_objs)
            if "grand_total" in t and to_paise(float(t["grand_total"]))!=totals["grand_total"]:
                raise ValueError("totals do not match")

            tender_objs=[]
            for seq, td in enumerate(t.get("tenders", []), 1):
                tender_objs.append(make_tender(
                    txn_id, td.get("seq", seq), td["method"],
                    to_paise(float(td["amount"])), td.get("reference"),
                ))
            validate_tender(totals["grand_total"], tender_objs)
            approval=allow_discount(
                txn_id, totals["needs_approval"], t.get("manager_id"),
                t.get("manager_pin"), t.get("reason_code"),
            )

            db.session.add(TxnModel(
                txn_id=txn_id,
                store_id=t.get("store_id", Config.STORE_ID),
                till_id=t.get("till_id", Config.TILL_ID),
                cashier_id=t.get("cashier_id", "C01"),
                business_date=date.today(),
                status="completed",
                subtotal=round(totals["subtotal"]/100, 2),
                discount_total=round(totals["discount_total"]/100, 2),
                tax_total=round(totals["tax_total"]/100, 2),
                grand_total=round(totals["grand_total"]/100, 2),
                offline=True,
                synced_at=datetime.now(timezone.utc),
            ))
            for l in line_objs:
                db.session.add(TxnLineModel(
                    txn_id=txn_id, line_no=l.line_no, sku_id=l.sku_id,
                    qty=l.qty, unit_price=round(l.unit_price/100, 2),
                    line_discount_pct=l.line_discount_pct, tax_rate=l.tax_rate,
                    line_total=round(l.line_total/100, 2),
                ))
            for td in tender_objs:
                db.session.add(TenderModel(
                    txn_id=txn_id, seq=td.seq, method=td.method,
                    amount=round(td.amount/100, 2), reference=td.reference,
                ))
            if approval:
                save_approval(approval)
            db.session.commit()
            seen.add(txn_id)
            accepted.append(txn_id)
        except Exception as err:
            db.session.rollback()
            rejected.append({"txn_id": txn_id, "reason": str(err)})

    return jsonify({"accepted": accepted, "duplicates": duplicates, "rejected": rejected}), 200
