"""Returns: POST /api/v1/transactions/{txn_id}/returns and POST /api/v1/returns/no-receipt."""
from __future__ import annotations

import re
import uuid
from datetime import date, datetime
from typing import Any

from flask import Blueprint, Response, jsonify, request

from pos.api.transactions import optional_text, parse_decimal, text_field
from pos.database import repository
from pos.domain.models import TENDER_CLASSES, ReturnLine, TransactionLine
from pos.domain.money import decimal_to_paise, paise_to_decimal
from pos.domain.returns import (create_return, create_return_no_receipt,
                                status_after_return)
from pos.exceptions import RequestError

bp = Blueprint("returns", __name__, url_prefix="/api/v1")

# what the Sprint 1 functions say -> the HTTP status from TDD section 14 (anything else: 400)
RETURN_ERROR_STATUS = {
    "quantity exceeds sold": 422,
    "older than 30 days": 422,
    "line not found": 422,
}
NO_RECEIPT_ERROR_STATUS = {
    "daily limit reached": 403,
    "manager approval required": 403,
}


# ---- reading the request --------------------------------------------------

def read_json_object() -> dict[str, Any]:
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise RequestError("body must be a JSON object")
    return body


def whole_number(value: Any, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise RequestError(f"{field} must be a whole number, 1 or more")
    return value


def non_empty_list(raw: Any) -> list[Any]:
    if not isinstance(raw, list) or not raw:
        raise RequestError("lines must be a non-empty list")
    return raw


def parse_return_lines(raw: Any) -> list[dict[str, int]]:
    """[{"line_no": 1, "qty": 1}, ...] as create_return wants them."""
    request_lines = []
    seen = set()
    for number, item in enumerate(non_empty_list(raw), start=1):
        if not isinstance(item, dict):
            raise RequestError(f"line {number} must be an object")
        line_no = whole_number(item.get("line_no"), f"line {number}: line_no")
        qty = whole_number(item.get("qty"), f"line {number}: qty")
        if line_no in seen:
            raise RequestError(f"line_no {line_no} is repeated")
        seen.add(line_no)
        request_lines.append({"line_no": line_no, "qty": qty})
    return request_lines


def parse_no_receipt_lines(raw: Any, return_id: str) -> list[TransactionLine]:
    """Items brought back without a receipt are refunded at today's price (no discount)."""
    lines = []
    for number, item in enumerate(non_empty_list(raw), start=1):
        if not isinstance(item, dict):
            raise RequestError(f"line {number} must be an object")
        price = parse_decimal(item.get("unit_price"), f"line {number}: unit_price")
        if price <= 0:
            raise RequestError(f"line {number}: unit_price must be above zero")
        lines.append(TransactionLine(
            return_id, number, text_field(item, "sku_id", 30),
            whole_number(item.get("qty"), f"line {number}: qty"),
            decimal_to_paise(price), 0, 0))
    return lines


def parse_mobile(value: Any) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"\d{10}", value):
        raise RequestError("mobile must be a 10-digit number")
    return value


def answer(return_id: str, refund_paise: int) -> tuple[Response, int]:
    return jsonify(return_id=return_id, refund_amount=paise_to_decimal(refund_paise)), 201


# ---- return against a receipt ---------------------------------------------

@bp.post("/transactions/<txn_id>/returns")
def return_items(txn_id: str) -> tuple[Response, int]:
    try:
        txn_id = str(uuid.UUID(txn_id))
    except ValueError:
        raise RequestError("txn_id in the URL must be a UUID") from None

    body = read_json_object()
    request_lines = parse_return_lines(body.get("lines"))
    if body.get("refund_tender") not in TENDER_CLASSES:
        raise RequestError(f"refund_tender must be one of {tuple(TENDER_CLASSES)}")

    sale = repository.load_sale_for_return(txn_id)
    if sale is None:
        raise RequestError("sale not found", 404)
    original_txn, original_lines, already_returned = sale
    if original_txn.status == "voided":
        raise RequestError("a voided sale cannot be returned", 422)

    return_id = str(uuid.uuid4())
    result = create_return(original_txn, original_lines, already_returned,
                           request_lines, date.today(), return_id)
    if not result["valid"]:
        raise RequestError(result["error"], RETURN_ERROR_STATUS.get(result["error"], 400))

    return_lines: list[ReturnLine] = result["return_lines"]
    repository.save_return(return_lines, txn_id,
                           status_after_return(original_lines, already_returned, return_lines))
    return answer(return_id, sum(item.refund_amount for item in return_lines))


# ---- return without a receipt ---------------------------------------------

@bp.post("/returns/no-receipt")
def return_without_receipt() -> tuple[Response, int]:
    body = read_json_object()
    return_id = str(uuid.uuid4())
    mobile = parse_mobile(body.get("mobile"))
    lines = parse_no_receipt_lines(body.get("lines"), return_id)
    manager_id = optional_text(body, "manager_id", 50)
    manager_pin = optional_text(body, "manager_pin", 20)

    now = datetime.now()
    result = create_return_no_receipt(
        mobile, lines, repository.returned_today(mobile, now), return_id,
        manager_id, manager_pin)
    if not result["valid"]:
        raise RequestError(result["error"], NO_RECEIPT_ERROR_STATUS.get(result["error"], 400))

    repository.save_no_receipt_return(result["return_lines"], mobile, result["approval"], now)
    return answer(return_id, result["refund_amount"])