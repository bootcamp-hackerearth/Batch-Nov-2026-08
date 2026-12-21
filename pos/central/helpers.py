from flask import request

from pos.central.models import ApprovalLogModel, db


def save_approval(log):
    #same 6 cols everytime so keep in 1 place
    db.session.add(ApprovalLogModel(
        id=log.id, txn_id=log.txn_id, action=log.action,
        manager_id=log.manager_id, reason_code=log.reason_code, created_at=log.created_at,
    ))


def json_body():
    #only allow json object as body
    data=request.get_json(silent=True)
    if data is None:
        if request.get_data(as_text=True).strip():
            raise ValueError("invalid json body")
        return {}
    if not isinstance(data, dict):
        raise ValueError("json body must be an object")
    return data
