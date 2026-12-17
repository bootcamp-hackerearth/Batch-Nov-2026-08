from datetime import date
import uuid

from flask import Blueprint, jsonify, request

from pos.central.helpers import save_approval
from pos.central.models import TenderModel, TxnLineModel, TxnModel, db
from pos.config import Config
from pos.domain.discounts import allow_discount
from pos.domain.models import Txn, Txn_line, to_paise
from pos.domain.tenders import make_tender, validate_tender
from pos.domain.totals import calc_totals
from pos.till.void_services import void_sale

transactions_bp=Blueprint("transactions", __name__, url_prefix="/api/v1")


def txn_json(t):
    # 1 bill + its lines, tenders and returns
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
    data=request.get_json(silent=True) or {}
    if not data.get("lines") or not data.get("tenders"):
        raise ValueError("lines and tenders are required")

    # if same txn_id already saved, just return old bill (no duplicate)
    txn_id=data.get("txn_id") or str(uuid.uuid4())
    old=db.session.get(TxnModel, txn_id)
    if old:
        return jsonify({"txn_id": old.txn_id, "grand_total": float(old.grand_total), "tax_total": float(old.tax_total)}), 200

    # check item totals & discount pin
    lines=[]
    for i, item in enumerate(data["lines"], 1):
        lines.append(Txn_line(
            txn_id, i, item["sku_id"], int(item["qty"]),
            to_paise(float(item["unit_price"])),
            float(item.get("line_discount_pct", 0)),
            int(item.get("tax_rate", 18)),
        ))

    totals=calc_totals(lines)
    approval=allow_discount(
        txn_id, totals["needs_approval"], data.get("manager_id"),
        data.get("manager_pin"), data.get("reason_code"),
    )

    # check payments cover grand_total
    tenders=[]
    for seq, t in enumerate(data["tenders"], 1):
        tenders.append(make_tender(txn_id, seq, t["method"], to_paise(float(t["amount"])), t.get("reference")))
    validate_tender(totals["grand_total"], tenders)

    # save bill, lines, tenders, and approval log to mysql
    try:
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
            save_approval(approval)

        db.session.commit()
    except Exception:
        # if any insert fails, dont leave half a bill in the db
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
    txn_row=db.session.get(TxnModel, txn_id)
    if not txn_row:
        return jsonify({"error": "Txn not found"}), 404
    data=request.get_json(silent=True) or {}
    txn_obj=Txn(
        txn_row.txn_id, txn_row.store_id, txn_row.till_id,
        txn_row.cashier_id, txn_row.business_date, txn_row.status,
    )
    log=void_sale(txn_obj, date.today(), data.get("manager_id"), data.get("manager_pin"), data.get("reason_code"))
    txn_row.status=txn_obj.status
    save_approval(log)
    db.session.commit()
    return jsonify({"status": "voided"}), 200
