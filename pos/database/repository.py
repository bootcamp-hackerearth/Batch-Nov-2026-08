"""Saving and finding sales in the database."""
from __future__ import annotations

from datetime import datetime, time, timedelta
from decimal import Decimal

from sqlalchemy import func

from pos.database import db
from pos.database import models as db_models
from pos.domain import models as domain_models
from pos.domain.money import decimal_to_paise, paise_to_decimal
from pos.domain.totals import calculate_line


def find_transaction(txn_id: str) -> db_models.Txn | None:
    return db.session.get(db_models.Txn, txn_id)


def save_sale(txn: domain_models.Transaction,
              lines: list[domain_models.TransactionLine],
              tenders: list[domain_models.Tender],
              approval: domain_models.ApprovalLog | None,
              synced_at: datetime | None = None) -> None:
    """Save the whole sale, or nothing at all (commit, or rollback on any error)."""
    try:
        db.session.add(db_models.Txn(
            txn_id=txn.txn_id, store_id=txn.store_id, till_id=txn.till_id,
            cashier_id=txn.cashier_id, business_date=txn.business_date, status=txn.status,
            subtotal=paise_to_decimal(txn.subtotal),
            discount_total=paise_to_decimal(txn.discount_total),
            tax_total=paise_to_decimal(txn.tax_total),
            grand_total=paise_to_decimal(txn.grand_total),
            offline=txn.offline, synced_at=synced_at))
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

# ---- returns ---------------------------------------------------------------

def load_sale_for_return(txn_id: str) -> tuple[domain_models.Transaction,
                                                list[domain_models.TransactionLine],
                                                dict[int, int]] | None:
    """Read a sale, its lines and how much of each line was already returned.

    The sale row is locked (FOR UPDATE) until the request ends, so two returns of
    the same sale cannot both pass the quantity check at the same time.
    """
    row = db.session.get(db_models.Txn, txn_id, with_for_update=True)
    if row is None:
        return None

    sale = domain_models.Transaction(
        row.txn_id, row.store_id, row.till_id, row.cashier_id, row.business_date,
        status=row.status, subtotal=decimal_to_paise(row.subtotal),
        discount_total=decimal_to_paise(row.discount_total),
        tax_total=decimal_to_paise(row.tax_total),
        grand_total=decimal_to_paise(row.grand_total), offline=row.offline)

    line_rows = (db.session.query(db_models.TxnLine)
                 .filter_by(txn_id=txn_id).order_by(db_models.TxnLine.line_no).all())
    lines = [domain_models.TransactionLine(
                r.txn_id, r.line_no, r.sku_id, r.qty, decimal_to_paise(r.unit_price),
                r.line_discount_pct, r.tax_rate, decimal_to_paise(r.line_total))
             for r in line_rows]

    totals = (db.session.query(db_models.ReturnLine.line_no,
                               func.sum(db_models.ReturnLine.qty_returned))
              .filter(db_models.ReturnLine.original_txn_id == txn_id)
              .group_by(db_models.ReturnLine.line_no).all())
    already_returned = {line_no: int(total) for line_no, total in totals}
    return sale, lines, already_returned


def save_return(return_lines: list[domain_models.ReturnLine], txn_id: str,
                new_status: str) -> None:
    """Save a return against a receipt and update the sale's status, or nothing at all."""
    try:
        for item in return_lines:
            db.session.add(db_models.ReturnLine(
                return_id=item.return_id, line_no=item.line_no, original_txn_id=txn_id,
                qty_returned=item.qty_returned,
                refund_amount=paise_to_decimal(item.refund_amount)))
        sale_row = db.session.get(db_models.Txn, txn_id)
        if sale_row is not None:
            sale_row.status = new_status
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise


def returned_today(mobile: str, now: datetime) -> int:
    """What this customer has already been refunded today without a receipt, in paise."""
    start = datetime.combine(now.date(), time.min)
    total = (db.session.query(func.coalesce(func.sum(db_models.ReturnLine.refund_amount), 0))
             .filter(db_models.ReturnLine.mobile == mobile,
                     db_models.ReturnLine.created_at >= start,
                     db_models.ReturnLine.created_at < start + timedelta(days=1))
             .scalar())
    return decimal_to_paise(Decimal(str(total)))


def save_no_receipt_return(return_lines: list[domain_models.ReturnLine], mobile: str,
                           approval: domain_models.ApprovalLog | None,
                           now: datetime) -> None:
    """Save a return without receipt (and the manager's approval), or nothing at all."""
    try:
        for item in return_lines:
            db.session.add(db_models.ReturnLine(
                return_id=item.return_id, line_no=item.line_no, original_txn_id=None,
                mobile=mobile, qty_returned=item.qty_returned,
                refund_amount=paise_to_decimal(item.refund_amount), created_at=now))
        if approval is not None:
            # a no-receipt return has no sale, so the approval's txn_id stays empty
            db.session.add(db_models.ApprovalLog(
                id=approval.id, txn_id=None, action=approval.action,
                manager_id=approval.manager_id, reason_code=approval.reason_code))
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

# ---- void ------------------------------------------------------------------

def lock_transaction(txn_id: str) -> domain_models.Transaction | None:
    """Read a sale and lock its row until the request ends (so a void and a return cannot mix)."""
    row = db.session.get(db_models.Txn, txn_id, with_for_update=True)
    if row is None:
        return None
    return domain_models.Transaction(
        row.txn_id, row.store_id, row.till_id, row.cashier_id, row.business_date,
        status=row.status, subtotal=decimal_to_paise(row.subtotal),
        discount_total=decimal_to_paise(row.discount_total),
        tax_total=decimal_to_paise(row.tax_total),
        grand_total=decimal_to_paise(row.grand_total), offline=row.offline)


def save_void(txn_id: str, approval: domain_models.ApprovalLog) -> None:
    """Mark the sale as voided and log the manager's approval, or do nothing at all.

    Nothing is deleted: the sale, its lines and its tenders stay as they were.
    """
    try:
        row = db.session.get(db_models.Txn, txn_id)
        if row is not None:
            row.status = "voided"
        db.session.add(db_models.ApprovalLog(
            id=approval.id, txn_id=approval.txn_id, action=approval.action,
            manager_id=approval.manager_id, reason_code=approval.reason_code))
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise