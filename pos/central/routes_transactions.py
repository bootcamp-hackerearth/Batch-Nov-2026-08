from datetime import date

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError

from pos.central.helpers import json_body, save_approval
from pos.central.models import TenderModel, TxnLineModel, TxnModel, db
from pos.config import Config
from pos.domain.discounts import allow_discount
from pos.domain.models import Txn, Txn_line, to_paise, to_whole
from pos.domain.tenders import make_tender, validate_tender
from pos.domain.totals import calc_totals
from pos.till.void_services import void_sale

transactions_bp=Blueprint("transactions", __name__, url_prefix="/api/v1")


def txn_json(t):
    #1 bill wit its lines, tenders and returns
    lines=[{"line_no": l.line_no, "sku_id": l.sku_id, "qty": l.qty, "unit_price": float(l.unit_price), "line_discount_pct": float(l.line_discount_pct), "tax_rate": l.tax_rate, "line_total": float(l.line_total)} for l in t.lines]
    tenders=[{"seq": x.seq, "method": x.method, "amount": float(x.amount), "reference": x.reference} for x in t.tenders]
    returns=[{"return_id": r.return_id, "line_no": r.line_no, "qty_returned": r.qty_returned, "refund_amount": float(r.refund_amount)} for r in t.returns]
    return {"txn_id": t.txn_id, "store_id": t.store_id, "till_id": t.till_id, "cashier_id": t.cashier_id,
            "business_date": str(t.business_date), "status": t.status, "subtotal": float(t.subtotal),
            "discount_total": float(t.discount_total), "tax_total": float(t.tax_total),
            "grand_total": float(t.grand_total), "offline": t.offline,
            "lines": lines, "tenders": tenders, "returns": returns}


@transactions_bp.route("/health")
def health():
    return jsonify({"status": "ok"}), 200


@transactions_bp.route("/transactions", methods=["POST"])
def create_transaction():
    data=json_body()
    raw_lines=data.get("lines")
    raw_tenders=data.get("tenders")
    if not isinstance(raw_lines, list) or not raw_lines or not isinstance(raw_tenders, list) or not raw_tenders:
        raise ValueError("lines and tenders are required")
 
    txn_id=str(data.get("txn_id") or "").strip()    #txn_id is the idempotency key so client must send it
    if not txn_id:
        raise ValueError("txn_id is required")
  

    #if same txn_id already saved jsut give back old bill (no dup)
    old=db.session.get(TxnModel, txn_id)
    if old:
        return jsonify({"txn_id": old.txn_id, "grand_total": float(old.grand_total), "tax_total": float(old.tax_total)}), 200

    store_id=str(data.get("store_id") or Config.STORE_ID).strip()
    till_id=str(data.get("till_id") or Config.TILL_ID).strip()
    cashier_id=str(data.get("cashier_id") or "C01").strip()

    offline=bool(data.get("offline", False))


    #check item totals
    lines=[]
    for i, item in enumerate(raw_lines, 1):      #going through input lines of sale
        if not isinstance(item, dict):   
            raise ValueError(f"line {i} must be an object")
        sku_id=str(item.get("sku_id") or "").strip()

        if not sku_id or item.get("qty") is None or item.get("unit_price") is None:
            raise ValueError(f"line {i} needs sku_id, qty and unit_price")
        try:
            qty=to_whole(item["qty"])
            unit_price=to_paise(float(item["unit_price"]))
            disc=float(item.get("line_discount_pct", 0))
            tax_rate=to_whole(item.get("tax_rate", 18))

        except (TypeError, ValueError, OverflowError):
            raise ValueError(f"line {i} has invalid numbers")
        lines.append(Txn_line(
            txn_id, i, sku_id, qty,
            unit_price, disc, tax_rate,
        ))

    totals=calc_totals(lines)    #returns sub,dis,tax,grand,need_app

    if totals["needs_approval"]:           
        approval=allow_discount(
                txn_id,
                totals["needs_approval"],
                manager_id=data.get("manager_id"),
                manager_pin=data.get("manager_pin"),
                reason_code=data.get("reason_code"),
            )              #returns the id,amount, lines({no:qty})
    else:
        approval=None




    tenders=[]  #make sure payments cover grand_total

    for seq, t in enumerate(raw_tenders, 1):   
        if not isinstance(t, dict):
            raise ValueError(f"tender {seq} must be an object")
        if not t.get("method") or t.get("amount") is None:
            raise ValueError(f"tender {seq} needs method and amount")
        
        try:
            amount=to_paise(float(t["amount"]))
        except (TypeError, ValueError, OverflowError) as err:
            raise ValueError(f"tender {seq} amount is invalid, {err}")
        tenders.append(make_tender(txn_id, seq, t["method"], amount, t.get("reference")))  #cash/card/upi checks
    validate_tender(totals["grand_total"], tenders)  ##paid must cover grand total

    #save bill, lines, tenders & approval log to mysql in 1 go
    try:
        db.session.add(TxnModel(
            txn_id=txn_id,
            store_id=store_id,
            till_id=till_id,
            cashier_id=cashier_id,
            business_date=date.today(),
            status="completed",
            subtotal=totals["subtotal"]/100,
            discount_total=totals["discount_total"]/100,
            tax_total=totals["tax_total"]/100,
            grand_total=totals["grand_total"]/100,
            offline=offline,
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
            save_approval(approval)

        db.session.commit()
    except IntegrityError: #race condition check 
        db.session.rollback()
        old=db.session.get(TxnModel, txn_id)
        if old:
            return jsonify({"txn_id": old.txn_id, "grand_total": float(old.grand_total), "tax_total": float(old.tax_total)}), 200
        raise
    except Exception:  #if any insert fails then rollback, dont leave half a bill in db
        db.session.rollback()
        raise

    return jsonify({"txn_id": txn_id, "grand_total": totals["grand_total"]/100, "tax_total": totals["tax_total"]/100}), 201


@transactions_bp.route("/transactions", methods=["GET"])
def list_transactions():
    q=TxnModel.query
    if request.args.get("store_id"):
        q=q.filter_by(store_id=request.args["store_id"])
    if request.args.get("till_id"):
        q=q.filter_by(till_id=request.args["till_id"])
    rows=q.order_by(TxnModel.txn_id).all()
    return jsonify({"count": len(rows), "transactions": [txn_json(t) for t in rows]}), 200


@transactions_bp.route("/transactions/<txn_id>", methods=["GET"])
def get_transaction(txn_id):
    txn_row=db.session.get(TxnModel, txn_id)
    if not txn_row:
        return jsonify({"error": "Txn not found"}), 404
    return jsonify(txn_json(txn_row)), 200


@transactions_bp.route("/transactions/<txn_id>/void", methods=["POST"])
def void_transaction_api(txn_id):
    txn_row=db.session.get(TxnModel, txn_id)   #ccheck existing 
    if not txn_row:
        return jsonify({"error": "Txn not found"}), 404
    data=json_body()
    txn_obj=Txn(
        txn_row.txn_id, txn_row.store_id, txn_row.till_id,
        txn_row.cashier_id, txn_row.business_date, txn_row.status,
    )    #creaste Txn object of domain class rule , to check for validation , 
    log=void_sale(txn_obj, date.today(), data.get("manager_id"), data.get("manager_pin"), data.get("reason_code")) #check pin/same day/completed/reason
    txn_row.status=txn_obj.status     
    save_approval(log)
    db.session.commit()
    return jsonify({"status": "voided"}), 200
