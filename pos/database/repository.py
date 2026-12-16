"""Saving and finding sales in the database."""
from __future__ import annotations

from pos.database import db
from pos.database import models as db_models
from pos.domain import models as domain_models
from pos.domain.money import paise_to_decimal
from pos.domain.totals import calculate_line


def find_transaction(txn_id: str) -> db_models.Txn | None:
    return db.session.get(db_models.Txn, txn_id)


def save_sale(txn: domain_models.Transaction,
              lines: list[domain_models.TransactionLine],
              tenders: list[domain_models.Tender],
              approval: domain_models.ApprovalLog | None) -> None:
    """Save the whole sale, or nothing at all (commit, or rollback on any error)."""
    try:
        db.session.add(db_models.Txn(
            txn_id=txn.txn_id, store_id=txn.store_id, till_id=txn.till_id,
            cashier_id=txn.cashier_id, business_date=txn.business_date, status=txn.status,
            subtotal=paise_to_decimal(txn.subtotal),
            discount_total=paise_to_decimal(txn.discount_total),
            tax_total=paise_to_decimal(txn.tax_total),
            grand_total=paise_to_decimal(txn.grand_total),
            offline=txn.offline))
        db.session.flush()              # the header first: the rows below point to it

        for line in lines:
            db.session.add(db_models.TxnLine(
                txn_id=txn.txn_id, line_no=line.line_no, sku_id=line.sku_id, qty=line.qty,
                unit_price=paise_to_decimal(line.unit_price),
                line_discount_pct=line.line_discount_pct, tax_rate=line.tax_rate,
                line_total=paise_to_decimal(calculate_line(line)[2])))

        for tender in tenders:
            db.session.add(db_models.Tender(
                txn_id=txn.txn_id, seq=tender.seq, method=tender.method,
                amount=paise_to_decimal(tender.amount), reference=tender.reference))

        if approval is not None:
            db.session.add(db_models.ApprovalLog(
                id=approval.id, txn_id=approval.txn_id, action=approval.action,
                manager_id=approval.manager_id, reason_code=approval.reason_code))

        db.session.commit()
    except Exception:
        db.session.rollback()
        raise