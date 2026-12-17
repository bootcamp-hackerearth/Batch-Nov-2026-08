from datetime import datetime

from flask import Blueprint, jsonify, request

from pos.central.models import ReturnLineModel, TenderModel, TxnModel, db
from pos.domain.models import to_paise
from pos.reports.reconciliation import reconcile_till

reconciliation_bp=Blueprint("reconciliation", __name__, url_prefix="/api/v1")


@reconciliation_bp.route("/reconciliation", methods=["GET"])
def reconciliation_api():
    store_id=request.args.get("store_id")
    till_id=request.args.get("till_id")
    day=request.args.get("date")
    if not store_id or not till_id or not day:
        raise ValueError("store_id, till_id, and date are required")
    try:
        biz_date=datetime.strptime(day,"%Y-%m-%d").date()
    except ValueError:
        raise ValueError("Invalid date format")

    #404 if the store or till as never used
    used=db.session.query(TxnModel.txn_id).filter_by(store_id=store_id, till_id=till_id).first()
    if not used:
        return jsonify({"error": "Store or till not found"}), 404

    bills=(TxnModel.query
           .filter_by(store_id=store_id, till_id=till_id, business_date=biz_date)
           .filter(TxnModel.status!='voided').all())

    sales=[to_paise(float(b.grand_total)) for b in bills]

    refund_rows=(db.session.query(ReturnLineModel.refund_amount)
        .join(TxnModel, ReturnLineModel.original_txn_id==TxnModel.txn_id)
        .filter(TxnModel.store_id==store_id, TxnModel.till_id==till_id,
                TxnModel.business_date==biz_date, TxnModel.status!='voided').all())
    refunds=[to_paise(float(r[0])) for r in refund_rows]

    tender_rows=(db.session.query(TenderModel.txn_id, TenderModel.amount, TxnModel.grand_total)
        .join(TxnModel, TenderModel.txn_id==TxnModel.txn_id)
        .filter(TxnModel.store_id==store_id, TxnModel.till_id==till_id,
                TxnModel.business_date==biz_date, TxnModel.status!='voided').all())
    tenders=[]
    paid={}
    grand={}
    for txn_id , amount , grand_total in tender_rows:
        p=to_paise(float(amount))
        tenders.append(p)
        paid[txn_id]=paid.get(txn_id,0)+p
        grand[txn_id]=to_paise(float(grand_total))

    changes=[]
    for txn_id , total_paid in paid.items():
        extra=total_paid-grand[txn_id]
        if extra>0:
            changes.append(extra)

    # refunds were also paid out from the till
    changes=changes+refunds
    report=reconcile_till(store_id, till_id, biz_date, sales, refunds, tenders, changes)

    return jsonify({
        "difference": report["difference"]/100,
        "exceptions": report["exceptions"],
    }), 200
