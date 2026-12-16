"""POST /api/v1/transactions: create a completed sale (F-01), idempotent on txn_id."""
from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any

from flask import Blueprint, Response, jsonify, request
from sqlalchemy.exc import IntegrityError

from pos import config
from pos.database import repository
from pos.domain.models import TransactionLine, make_tender
from pos.domain.money import decimal_to_paise, paise_to_decimal
from pos.domain.sales import create_sale
from pos.exceptions import RequestError

bp = Blueprint("transactions", __name__, url_prefix="/api/v1")

TAX_RATES = (5, 12, 18, 28)

# what create_sale says -> the HTTP status from TDD section 14 (anything else is a bad body: 400)
ERROR_STATUS = {
    "manager approval required": 403,
    "tender short": 422,
    "tender does not match total": 422,
}


# ---- reading the request --------------------------------------------------

def read_txn_id(header_value: str | None) -> str:
    if not header_value:
        raise RequestError("Idempotency-Key header is required (the txn_id)")
    try:
        return str(uuid.UUID(header_value))
    except ValueError:
        raise RequestError("Idempotency-Key must be a UUID") from None


def text_field(data: dict[str, Any], name: str, max_length: int,
               default: str | None = None) -> str:
    value = data.get(name, default)
    if value is None or value == "":
        raise RequestError(f"{name} is required")
    if not isinstance(value, str) or len(value) > max_length:
        raise RequestError(f"{name} must be text of at most {max_length} characters")
    return value


def optional_text(data: dict[str, Any], name: str, max_length: int) -> str | None:
    if data.get(name) is None:
        return None
    return text_field(data, name, max_length)


def parse_decimal(value: Any, field: str) -> Decimal:
    """Read a number with at most 2 decimals, exactly (never as a float calculation)."""
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise RequestError(f"{field} must be a number")
    try:
        amount = Decimal(str(value))
        if not amount.is_finite():
            raise RequestError(f"{field} must be a number")
        if amount != amount.quantize(Decimal("0.01")):
            raise RequestError(f"{field} can have at most 2 decimal places")
    except InvalidOperation:
        raise RequestError(f"{field} must be a number") from None
    return amount


def parse_lines(raw: Any, txn_id: str) -> list[TransactionLine]:
    if not isinstance(raw, list) or not raw:
        raise RequestError("lines must be a non-empty list")
    lines = []
    for number, item in enumerate(raw, start=1):
        label = f"line {number}"
        if not isinstance(item, dict):
            raise RequestError(f"{label} must be an object")
        qty = item.get("qty")
        if isinstance(qty, bool) or not isinstance(qty, int) or qty < 1:
            raise RequestError(f"{label}: qty must be a whole number, 1 or more")
        tax_rate = item.get("tax_rate")
        if isinstance(tax_rate, bool) or tax_rate not in TAX_RATES:
            raise RequestError(f"{label}: tax_rate must be one of {TAX_RATES}")
        price = parse_decimal(item.get("unit_price"), f"{label}: unit_price")
        discount = parse_decimal(item.get("line_discount_pct", 0), f"{label}: line_discount_pct")
        if price < 0:
            raise RequestError(f"{label}: unit_price cannot be negative")
        if not 0 <= discount <= 100:
            raise RequestError(f"{label}: line_discount_pct must be from 0 to 100")
        lines.append(TransactionLine(
            txn_id, number, text_field(item, "sku_id", 30), qty,
            decimal_to_paise(price), discount, tax_rate))
    return lines


def parse_tenders(raw: Any, txn_id: str) -> list[Any]:
    if not isinstance(raw, list) or not raw:
        raise RequestError("tenders must be a non-empty list")
    tenders = []
    for number, item in enumerate(raw, start=1):
        label = f"tender {number}"
        if not isinstance(item, dict):
            raise RequestError(f"{label} must be an object")
        amount = parse_decimal(item.get("amount"), f"{label}: amount")
        tenders.append(make_tender(
            txn_id, number, text_field(item, "method", 20), decimal_to_paise(amount),
            optional_text(item, "reference", 100)))
    return tenders


# ---- the endpoint ---------------------------------------------------------

def summary(txn_id: str, grand_total: Decimal, tax_total: Decimal) -> Response:
    # Decimal values are sent as text with 2 decimals, e.g. "2124.00": exact, no float rounding
    return jsonify(txn_id=txn_id, grand_total=grand_total, tax_total=tax_total)


@bp.post("/transactions")
def create_transaction() -> tuple[Response, int]:
    txn_id = read_txn_id(request.headers.get("Idempotency-Key"))

    # a repeated request returns the stored result and creates nothing new
    existing = repository.find_transaction(txn_id)
    if existing is not None:
        return summary(existing.txn_id, existing.grand_total, existing.tax_total), 200

    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise RequestError("body must be a JSON object")

    lines = parse_lines(body.get("lines"), txn_id)
    tenders = parse_tenders(body.get("tenders"), txn_id)
    approval = body.get("approval") or {}
    if not isinstance(approval, dict):
        raise RequestError("approval must be an object")
    try:
        business_date = date.fromisoformat(body.get("business_date") or date.today().isoformat())
    except (TypeError, ValueError):
        raise RequestError("business_date must look like 2026-12-03") from None
    if not isinstance(body.get("offline", False), bool):
        raise RequestError("offline must be true or false")

    result = create_sale(
        txn_id,
        text_field(body, "store_id", 20, default=config.STORE_ID),
        text_field(body, "till_id", 20, default=config.TILL_ID),
        text_field(body, "cashier_id", 50),
        business_date, lines, tenders,
        offline=body.get("offline", False),
        manager_id=optional_text(approval, "manager_id", 50),
        manager_pin=optional_text(approval, "manager_pin", 20),
        reason_code=optional_text(approval, "reason_code", 30))
    if not result["valid"]:
        raise RequestError(result["error"], ERROR_STATUS.get(result["error"], 400))

    txn = result["transaction"]
    try:
        repository.save_sale(txn, lines, tenders, result["approval"])
    except IntegrityError:
        # two identical requests arrived at the same time and the other one won
        existing = repository.find_transaction(txn_id)
        if existing is None:
            raise
        return summary(existing.txn_id, existing.grand_total, existing.tax_total), 200

    return summary(txn_id, paise_to_decimal(txn.grand_total),
                   paise_to_decimal(txn.tax_total)), 201