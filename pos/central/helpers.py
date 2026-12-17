from pos.central.models import ApprovalLogModel, db


def save_approval(log):
    # same 6 cols every time, so keep it in 1 place
    db.session.add(ApprovalLogModel(
        id=log.id, txn_id=log.txn_id, action=log.action,
        manager_id=log.manager_id, reason_code=log.reason_code, created_at=log.created_at,
    ))
