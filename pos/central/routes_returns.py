from datetime import date, datetime, timezone
import uuid

from sqlalchemy import func

from flask import Blueprint, jsonify

from pos.central.helpers import json_body, save_approval
from pos.central.models import ReturnLineModel, TxnLineModel, TxnModel, db
from pos.domain.models import Txn, Txn_line, to_paise, to_whole
from pos.domain.returns import clean_mobile, return_no_receipt, return_with_receipt

returns_bp=Blueprint("returns", __name__, url_prefix="/api/v1")


@returns_bp.route("/transactions/<txn_id>/returns", methods=["POST"])
def return_receipt_api(txn_id):
    txn_row=db.session.get(TxnModel, txn_id)
    if not txn_row:
        return jsonify({"error": "Txn not found"}), 404
    data=json_body()
    raw_lines=data.get("lines")
    if not isinstance(raw_lines, list) or not raw_lines:
        raise ValueError("no products recieved for return")
    items=[]
    for item in raw_lines:
        if not isinstance(item, dict):
            raise ValueError("each return line must be an object")
        if "line_no" not in item or "qty" not in item:
            raise ValueError("each return line needs line_no and qty")
        items.append({"line_no": item["line_no"], "qty": item["qty"]})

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

    #how much of each line was already returned b4
    old_returns={}
    for i in ReturnLineModel.query.filter_by(original_txn_id=txn_id).all():
        old_returns[i.line_no]=old_returns.get(i.line_no,0)+i.qty_returned

    org_txn=Txn(
        txn_row.txn_id, txn_row.store_id, txn_row.till_id,
        txn_row.cashier_id, txn_row.business_date, txn_row.status,
    )
    res=return_with_receipt(org_txn, org_lines, old_returns, items, date.today())

    #return_line pk is only return_id so each extra line needs own id
    try:
        for idx, returnlist in enumerate(res['return_lines']):
            row_id=returnlist.return_id if idx==0 else str(uuid.uuid4())
            db.session.add(ReturnLineModel(
                return_id=row_id,
                original_txn_id=returnlist.original_txn_id,
                line_no=returnlist.line_no,
                qty_returned=returnlist.qty_returned,
                refund_amount=round(returnlist.refund_amount/100,2),
                created_at=returnlist.created_at,
            ))

        txn_row.status=org_txn.status
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "return_id": res['return_id'],
        'refund_amount': round(res['refund_amount']/100,2),
    }),201


@returns_bp.route("/returns/no-receipt", methods=["POST"])
def return_no_receipt_api():
    data=json_body()
    mobile=clean_mobile(data.get('mobile'))

    if "refund_amount" in data:
        try:
            refund_paise=to_paise(float(data["refund_amount"]))
        except (TypeError, ValueError, OverflowError):
            raise ValueError("refund_amount is invalid")
    elif data.get("lines"):
        raw_lines=data["lines"]
        if not isinstance(raw_lines, list):
            raise ValueError("lines must be a list")
        refund_paise=0
        for item in raw_lines:
            if not isinstance(item, dict) or item.get("unit_price") is None:
                raise ValueError("each line needs unit_price")
            try:
                unit=to_paise(float(item["unit_price"]))
                qty=to_whole(item.get("qty", 1))
            except (TypeError, ValueError, OverflowError):
                raise ValueError("line has invalid unit_price or qty")
            if qty<1:
                raise ValueError("qty must be atleast 1")
            refund_paise+=unit*qty
    else:
        raise ValueError("refund amount or lines required")

    #created_at is in utc so compare with utc date only
    today_sum=db.session.query(func.coalesce(func.sum(ReturnLineModel.refund_amount),0)).filter(
        ReturnLineModel.mobile==mobile,
        func.date(ReturnLineModel.created_at)==str(datetime.now(timezone.utc).date()),).scalar()
    daily_paise=to_paise(float(today_sum))

    res=return_no_receipt(
        mobile, refund_paise, daily_paise, data.get("manager_id"), data.get("manager_pin"),
    )

    returnlist=res['return_lines'][0]
    try:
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
            save_approval(res["approval_log"])

        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify({
        "return_id": res["return_id"],
        "refund_amount": round(res["refund_amount"]/100,2),
    }),201
