"""Read-only report queries (SQL JOINs)."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from sqlalchemy import func, select

from pos.database import db
from pos.database import models as m

# A voided sale is reversed, so it does not count. Every other finished sale does.
COUNTED_STATUSES = ("completed", "partially_returned", "returned")


def store_exists(store_id: str) -> bool:
    return db.session.query(m.Txn.txn_id).filter(m.Txn.store_id == store_id).first() is not None


def till_exists(store_id: str, till_id: str) -> bool:
    return (db.session.query(m.Txn.txn_id)
            .filter(m.Txn.store_id == store_id, m.Txn.till_id == till_id).first()) is not None


def sales_of_the_day(store_id: str, till_id: str, business_date: date) -> list[Any]:
    """One row per sale of a till on a business date: its total, what was paid, what was refunded.

    The payments and the refunds are added up per sale first and joined afterwards.
    Joining the raw tender and return rows would repeat the sale's total once for every
    row they have and inflate every figure.
    """
    paid = (select(m.Tender.txn_id.label("txn_id"),
                   func.sum(m.Tender.amount).label("tendered"))
            .group_by(m.Tender.txn_id).cte("paid"))
    refunded = (select(m.ReturnLine.original_txn_id.label("txn_id"),
                       func.sum(m.ReturnLine.refund_amount).label("refunded"))
                .where(m.ReturnLine.original_txn_id.is_not(None))
                .group_by(m.ReturnLine.original_txn_id).cte("refunded"))

    query = (select(m.Txn.txn_id,
                    m.Txn.grand_total,
                    func.coalesce(paid.c.tendered, 0).label("tendered"),
                    func.coalesce(refunded.c.refunded, 0).label("refunded"))
             .select_from(m.Txn)
             .outerjoin(paid, paid.c.txn_id == m.Txn.txn_id)
             .outerjoin(refunded, refunded.c.txn_id == m.Txn.txn_id)
             .where(m.Txn.store_id == store_id,
                    m.Txn.till_id == till_id,
                    m.Txn.business_date == business_date,
                    m.Txn.status.in_(COUNTED_STATUSES))
             .order_by(m.Txn.txn_id))
    return list(db.session.execute(query).all())


def to_decimal(value: Any) -> Decimal:
    return Decimal(str(value))

def underpaid_sales(store_id: str, till_id: str, business_date: date) -> list[Any]:
    """Sales whose payments are below their total. The inner SELECT is correlated: it uses m.Txn.txn_id."""
    tendered = (select(func.coalesce(func.sum(m.Tender.amount), 0))
                .where(m.Tender.txn_id == m.Txn.txn_id)
                .correlate(m.Txn).scalar_subquery())
    query = (select(m.Txn.txn_id, m.Txn.grand_total, tendered.label("tendered"))
             .where(m.Txn.store_id == store_id, m.Txn.till_id == till_id,
                    m.Txn.business_date == business_date,
                    m.Txn.status.in_(COUNTED_STATUSES),
                    m.Txn.grand_total > tendered))
    return list(db.session.execute(query).all())