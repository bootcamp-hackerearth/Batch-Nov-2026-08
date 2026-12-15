from datetime import date
import uuid

from flask import Blueprint, jsonify, request

from pos.central.models import ApprovalLogModel, TenderModel, TxnLineModel, TxnModel, db
from pos.config import Config
from pos.domain.discounts import allow_discount
from pos.domain.models import Txn_line, to_paise
from pos.domain.tenders import make_tender, validate_tender
from pos.domain.totals import calc_totals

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