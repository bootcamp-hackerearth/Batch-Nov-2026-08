from datetime import date,datetime, timezone
from sqlalchemy import func
import uuid

from flask import Blueprint, jsonify, request

from pos.central.models import ApprovalLogModel, TenderModel, TxnLineModel, TxnModel, db, ReturnLineModel
from pos.config import Config
from pos.domain.discounts import allow_discount
from pos.domain.models import Txn, Txn_line, to_paise
from pos.domain.tenders import make_tender, validate_tender
from pos.domain.totals import calc_totals
from pos.domain.returns import return_no_receipt, return_with_receipt


from pos.reports.reconciliation import reconcile_till
from pos.till.void_services import void_sale

bp=Blueprint("pos_api", __name__, url_prefix="/api/v1")


@bp.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


@bp.route("/transactions", methods=["POST"])
def create_transaction():
    
    data=request.get_json(silent=True) or {}
    if not data.get("lines") or not data.get("tenders"):
        raise ValueError("lines and tenders are required")

    # if same txn_id already saved, just return old bill (no duplicate)
    txn_id=data.get("txn_id") or str(uuid.uuid4())
    old=db.session.get(TxnModel, txn_id)
    if old:
        return jsonify({"txn_id": old.txn_id, "grand_total": float(old.grand_total), "tax_total": float(old.tax_total)}), 200

    # 1. check item totals & discount pin
    lines=[]
    for i, item in enumerate(data["lines"], 1):
        lines.append(Txn_line(
            txn_id, i, item["sku_id"], int(item["qty"]),
            to_paise(float(item["unit_price"])),
            float(item.get("line_discount_pct", 0)),
            int(item.get("tax_rate", 18)),
        ))

    totals=calc_totals(lines)
    approval=allow_discount(txn_id, totals["needs_approval"], data.get("manager_id"), data.get("manager_pin"), data.get("reason_code"))

    # 2. check payments cover grand_total
    tenders=[]
    for seq, t in enumerate(data["tenders"], 1):
        tenders.append(make_tender(txn_id, seq, t["method"], to_paise(float(t["amount"])), t.get("reference")))
    validate_tender(totals["grand_total"], tenders)

    # 3. save bill, lines, tenders, and approval log to mysql
    db.session.add(TxnModel(
        txn_id=txn_id,
        store_id=data.get("store_id", Config.STORE_ID),
        till_id=data.get("till_id", Config.TILL_ID),
        cashier_id=data.get("cashier_id", "C01"),
        business_date=date.today(),
        status="completed",
        subtotal=totals["subtotal"]/100,
        discount_total=totals["discount_total"]/100,
        tax_total=totals["tax_total"]/100,
        grand_total=totals["grand_total"]/100,
        offline=bool(data.get("offline", False)),
    ))
    db.session.flush()
    for l in lines:
        db.session.add(TxnLineModel(
            txn_id=txn_id, line_no=l.line_no, sku_id=l.sku_id, qty=l.qty,
            unit_price=l.unit_price/100, line_discount_pct=l.line_discount_pct,
            tax_rate=l.tax_rate, line_total=l.line_total/100,
        ))
    for t in tenders:
        db.session.add(TenderModel(
            txn_id=txn_id, seq=t.seq, method=t.method,
            amount=t.amount/100, reference=t.reference,
        ))
    if approval:
        db.session.add(ApprovalLogModel(
            id=approval.id, txn_id=approval.txn_id, action=approval.action,
            manager_id=approval.manager_id, reason_code=approval.reason_code, created_at=approval.created_at,
        ))

    db.session.commit()
    return jsonify({"txn_id": txn_id, "grand_total": totals["grand_total"]/100, "tax_total": totals["tax_total"]/100}), 201




@bp.route("/transactions/<txn_id>/returns", methods=["POST"])
def return_receipt_api(txn_id):
    txn_row=db.session.get(TxnModel, txn_id)
    if not txn_row:
        return jsonify({"error": "Txn not found"}), 404
    data=request.get_json()
    if not data or not data.get("lines"):
        raise ValueError("no products recieved for return")
    
    line_row=TxnLineModel.query.filter_by(txn_id=txn_id).all()
    org_lines=[]
    for r in line_row:
        org_lines.append(Txn_line(
            txn_id=r.txn_id,
            line_no=r.line_no,
            sku_id=r.sku_id,
            qty=r.qty,
            unit_price=to_paise(float(r.unit_price)),
            line_discount_pct=float(r.line_discount_pct),
            tax_rate=r.tax_rate,
            line_total=to_paise(float(r.line_total)),

        ))

    old_returns={}
    for i in ReturnLineModel.query.filter_by(original_txn_id=txn_id).all():
        old_returns[i.line_no]=old_returns.get(i.line_no,0)+i.qty_returned

    org_txn=Txn(
        txn_row.txn_id, txn_row.store_id, txn_row.till_id,
        txn_row.cashier_id, txn_row.business_date, txn_row.status,
    )
    res=return_with_receipt(org_txn, org_lines, old_returns, data['lines'], date.today())


    for returnlist in res['return_lines']:
        db.session.add(ReturnLineModel(
            return_id=returnlist.return_id,
            original_txn_id=returnlist.original_txn_id,
            line_no=returnlist.line_no,
            qty_returned=returnlist.qty_returned,
            refund_amount=round(returnlist.refund_amount/100,2),
            created_at=returnlist.created_at,
        ))

    txn_row.status=org_txn.status
    db.session.commit()

    return jsonify({
        "return_id": res['return_id'],
        'refund_amount': round(res['refund_amount']/100,2),
    }),201




@bp.route("/returns/no-receipt", methods=["POST"])
def return_no_receipt_api():
    data=request.get_json() or {}
    mobile=data.get('mobile',"")

    if "refund_amount" in data:
        refund_paise=to_paise(float(data["refund_amount"]))
    elif data.get("lines"):
        refund_paise=sum(to_paise(float(i["unit_price"]))* int(i.get("qty",1)) for i in data["lines"])
    else:
        raise ValueError("refund amount or lines required")


    today_sum=db.session.query(func.coalesce(func.sum(ReturnLineModel.refund_amount),0)).filter(
        ReturnLineModel.mobile==mobile,
        func.date(ReturnLineModel.created_at)==date.today(),).scalar()
    daily_paise=to_paise(float(today_sum))

    res=return_no_receipt(
        mobile, refund_paise, daily_paise, data.get("manager_id"), data.get("manager_pin"),
    )


    returnlist=res['return_lines'][0]
    db.session.add(ReturnLineModel(
        return_id=returnlist.return_id,
        original_txn_id=None, 
        line_no=returnlist.line_no,
        qty_returned=returnlist.qty_returned,
        refund_amount=round(returnlist.refund_amount/100,2),
        mobile=mobile,
        created_at=returnlist.created_at,
    ))


    if res["approval_log"]:

        ap=res["approval_log"]
        db.session.add(ApprovalLogModel(
            id=ap.id,
            txn_id=ap.txn_id,
            action=ap.action,
            manager_id=ap.manager_id,
            reason_code=ap.reason_code,
            created_at=ap.created_at,
        ))

    db.session.commit()

    return jsonify({
        "return_id": res["return_id"],
        "refund_amount": round(res["refund_amount"]/100,2),
    }),201

@bp.route("/transactions/<txn_id>/void", methods=["POST"])
def voide_transaction_api(txn_id):
    txn_row=db.session.get(TxnModel,txn_id)
    if not txn_row:
        return jsonify({"error": "Txn not found"}), 404
    data=request.get_json() or {}
    txn_obj=Txn(
        txn_row.txn_id,
        txn_row.store_id,
        txn_row.till_id,
        txn_row.cashier_id,
        txn_row.business_date,
        txn_row.status,
    )
    log=void_sale(txn_obj, date.today(), data.get("manager_id"), data.get("manager_pin"), data.get("reason_code"),)
    
    txn_row.status=txn_obj.status

    db.session.add(ApprovalLogModel(
        id=log.id,
        txn_id=log.txn_id,
        action=log.action,
        manager_id=log.manager_id,
        reason_code=log.reason_code,
        created_at=log.created_at,
    ))
    db.session.commit()
    return jsonify({"status": "voided"}), 200


@bp.route("/sync", methods=["POST"])
def sync_api():
    data=request.get_json() or {}
    txns=data.get("transactions",[])
    if not isinstance(txns, list) or len(txns)>500:
        raise ValueError("invalid transactions format")

    accepted=[]
    duplicates=[]
    rejected=[]
    seen=set()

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
            if tender_objs:
                validate_tender(totals["grand_total"], tender_objs)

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
            db.session.commit()
            seen.add(txn_id)
            accepted.append(txn_id)
        except Exception as err:
            db.session.rollback()
            rejected.append({"txn_id": txn_id, "reason": str(err)})

    return jsonify({"accepted": accepted, "duplicates": duplicates, "rejected": rejected}), 200



@bp.route("/reconciliation", methods=["GET"])
def reconciliation_api():
    store_id=request.args.get("store_id")
    till_id=request.args.get("till_id")
    day=request.args.get("date")
    if not store_id or not till_id or not day:
        raise ValueError("store_id, till_id, and date are required")
    try:

        dateeee=datetime.strptime(day,"%Y-%m-%d").date()

    except ValueError:
        raise ValueError("Invalid date format")
    

    #404 if the store or till as never used
    if not db.session.query(TxnModel.txn_id).filter_by(store_id=store_id, till_id=till_id).first():
        return jsonify({"error": "Store or till not found"}), 404
    
    bills=TxnModel.query.filter_by(store_id=store_id, till_id=till_id, business_date=dateeee).filter(TxnModel.status!='voided').all()

    sales=[to_paise(float(b.grand_total)) for b in bills]

    refund_rows=(
        db.session.query(ReturnLineModel.refund_amount)
        .join(TxnModel, ReturnLineModel.original_txn_id==TxnModel.txn_id)
        .filter(
            TxnModel.store_id==store_id,
            TxnModel.till_id==till_id,
            TxnModel.business_date==dateeee,
            TxnModel.status!='voided',).all()

    )
    refunds=[to_paise(float(r[0])) for r in refund_rows]

    tender_rows=(db.session.query(TenderModel.txn_id, TenderModel.amount,TxnModel.grand_total)
    .join(TxnModel, TenderModel.txn_id==TxnModel.txn_id)
    .filter(
        TxnModel.store_id==store_id,
        TxnModel.till_id==till_id,
        TxnModel.business_date==dateeee,
        TxnModel.status!='voided',).all()
    )
    tenders=[]
    paid={}
    grand={}
    for txn_id , amount , grand_total in tender_rows:
        p=to_paise(float(amount))
        tenders.append(p)
        paid[txn_id]=paid.get(txn_id,0)+p
        grand[txn_id]=to_paise(float(grand_total))

    changes=[]
    for txn_id , totol_paid in paid.items():
        extra=totol_paid-grand[txn_id]
        if extra>0:
            changes.append(extra)
    
    report=reconcile_till(store_id, till_id, dateeee,sales, refunds, tenders, changes)

    return jsonify({
        "difference": report["difference"]/100,
        "exceptions":report["exceptions"],
    }),200
    