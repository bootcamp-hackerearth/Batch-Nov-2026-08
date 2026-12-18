"""GET /api/v1/reconciliation?store_id=&till_id=&date= : end-of-day reconciliation (F-08)."""
from __future__ import annotations

from datetime import date

from flask import Blueprint, Response, jsonify, request

from pos.database import reports
from pos.domain.money import decimal_to_paise, paise_to_decimal
from pos.exceptions import RequestError
from pos.reports.reconciliation import reconcile

bp = Blueprint("reconciliation", __name__, url_prefix="/api/v1")


def required_argument(name: str) -> str:
    value = request.args.get(name, "")
    if not value:
        raise RequestError(f"{name} is required")
    if len(value) > 20:
        raise RequestError(f"{name} must be at most 20 characters")
    return value


@bp.get("/reconciliation")
def reconciliation() -> Response:
    store_id = required_argument("store_id")
    till_id = required_argument("till_id")
    try:
        business_date = date.fromisoformat(request.args.get("date", ""))
    except ValueError:
        raise RequestError("date is required and must look like 2026-12-03") from None

    if not reports.store_exists(store_id):
        raise RequestError("unknown store", 404)
    if not reports.till_exists(store_id, till_id):
        raise RequestError("unknown till", 404)

    sales_total = refunds_total = taken_total = change_given = 0
    exceptions = []
    rows = reports.sales_of_the_day(store_id, till_id, business_date)
    for row in rows:
        grand_total = decimal_to_paise(reports.to_decimal(row.grand_total))
        taken = decimal_to_paise(reports.to_decimal(row.tendered))
        refunded = decimal_to_paise(reports.to_decimal(row.refunded))

        change = max(taken - grand_total, 0)          # money taken beyond the total went back as change
        sales_total += grand_total
        refunds_total += refunded
        taken_total += taken
        change_given += change

        short = grand_total - (taken - change)        # the sale is not fully paid
        if short != 0:
            exceptions.append({"txn_id": row.txn_id, "difference": paise_to_decimal(short)})

    # Refunds paid out count as negative tenders, so they leave both sides of the rule alike.
    tenders_total = taken_total - refunds_total
    result = reconcile(till_id, business_date.isoformat(), sales_total, refunds_total,
                       tenders_total, change_given)

    return jsonify(
        store_id=store_id, till_id=till_id, date=business_date.isoformat(),
        sales_count=len(rows),
        sales_total=paise_to_decimal(sales_total),
        refunds_total=paise_to_decimal(refunds_total),
        tenders_total=paise_to_decimal(tenders_total),
        change_given=paise_to_decimal(change_given),
        difference=paise_to_decimal(result["difference"]),
        exceptions=exceptions)