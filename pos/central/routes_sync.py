
from datetime import date,datetime,timezone
from flask import Blueprint,jsonify
from pos.central.helpers import json_body,save_approval
from pos.central.models import TenderModel,TxnLineModel,TxnModel,db
from pos.config import Config
from pos.domain.discounts import allow_discount
from pos.domain.models import Txn_line,to_paise,to_whole
from pos.domain.tenders import make_tender,validate_tender
from pos.domain.totals import calc_totals

sync_bp=Blueprint("sync",__name__,url_prefix="/api/v1")

@sync_bp.route("/sync",methods=["POST"])
def sync_api():
    data=json_body()
    txns=data.get("transactions",[])

    if not isinstance(txns,list) or len(txns)>500:
        raise ValueError("invalid transactions format")

    accepted=[]
    duplicates=[]
    rejected=[]
    seen=set()

    for t in txns:
        if not isinstance(t,dict):
            rejected.append({"txn_id":"","reason":"transaction must be an object"})
            continue

        txn_id=str(t.get("txn_id") or "").strip()
        if not txn_id:
            rejected.append({"txn_id":"","reason":"missing txn_id"})
            continue

        #skip already synced bills
        if txn_id in seen or db.session.get(TxnModel,txn_id):
            duplicates.append(txn_id)
            continue

        try:
            raw_lines=t.get("lines",[])
            if not isinstance(raw_lines,list):
                raise ValueError("lines must be a list")

            lines=[]
            for i,item in enumerate(raw_lines,1):
                if not isinstance(item,dict):
                    raise ValueError(f"line {i} must be an object")

                sku_id=str(item.get("sku_id") or "").strip()
                if not sku_id or item.get("qty") is None or item.get("unit_price") is None:
                    raise ValueError(f"line {i} needs sku_id, qty and unit_price")

                if len(sku_id)>30:
                    raise ValueError(f"line {i} sku_id too long")

                lines.append(Txn_line(
                    txn_id,
                    to_whole(item.get("line_no",i)),
                    sku_id,
                    to_whole(item["qty"]),
                    to_paise(float(item["unit_price"])),
                    float(item.get("line_discount_pct",0)),
                    to_whole(item.get("tax_rate",18))
                ))

            totals=calc_totals(lines)

            if "grand_total" in t and to_paise(float(t["grand_total"]))!=totals["grand_total"]:
                raise ValueError("totals do not match")

            raw_tenders=t.get("tenders",[])
            if not isinstance(raw_tenders,list):
                raise ValueError("tenders must be a list")

            tenders=[]
            for i,item in enumerate(raw_tenders,1):
                if not isinstance(item,dict):
                    raise ValueError(f"tender {i} must be an object")
                if not item.get("method") or item.get("amount") is None:
                    raise ValueError(f"tender {i} needs method and amount")

                tenders.append(make_tender(
                    txn_id,
                    to_whole(item.get("seq",i)),
                    item["method"],
                    to_paise(float(item["amount"])),
                    item.get("reference")
                ))

            validate_tender(totals["grand_total"],tenders)

            #check manager approval if discount needs it
            approval=None
            if totals["needs_approval"]:
                approval = allow_discount(
                    txn_id,
                    totals["needs_approval"],
                    manager_id=t.get("manager_id"),
                    manager_pin=t.get("manager_pin"),
                    reason_code=t.get("reason_code"),
                )

            #save transaction
            db.session.add(TxnModel(
                txn_id=txn_id,
                store_id=t.get("store_id") or Config.STORE_ID,
                till_id=t.get("till_id") or Config.TILL_ID,
                cashier_id=t.get("cashier_id") or "C01",
                business_date=date.today(),
                status="completed",
                subtotal=totals["subtotal"]/100,
                discount_total=totals["discount_total"]/100,
                tax_total=totals["tax_total"]/100,
                grand_total=totals["grand_total"]/100,
                offline=True,
                synced_at=datetime.now(timezone.utc)
            ))

            for l in lines:
                db.session.add(TxnLineModel(
                    txn_id=txn_id,
                    line_no=l.line_no,
                    sku_id=l.sku_id,
                    qty=l.qty,
                    unit_price=l.unit_price/100,
                    line_discount_pct=l.line_discount_pct,
                    tax_rate=l.tax_rate,
                    line_total=l.line_total/100
                ))

            for td in tenders:
                db.session.add(TenderModel(
                    txn_id=txn_id,
                    seq=td.seq,
                    method=td.method,
                    amount=td.amount/100,
                    reference=td.reference
                ))

            if approval:
                save_approval(approval)

            db.session.commit()
            seen.add(txn_id)
            accepted.append(txn_id)

        except Exception as err:
            db.session.rollback()
            rejected.append({"txn_id":txn_id,"reason":str(err)})

    return jsonify({
        "accepted":accepted,
        "duplicates":duplicates,
        "rejected":rejected
    }),200
