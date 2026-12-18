"""POST /api/v1/sync: accept the sales a till saved while it was offline (F-07)."""
from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from flask import Blueprint, Response, jsonify, request
from sqlalchemy.exc import IntegrityError

from pos.api.transactions import build_sale, parse_decimal
from pos.database import repository
from pos.domain.money import decimal_to_paise
from pos.exceptions import RequestError

bp = Blueprint("sync", __name__, url_prefix="/api/v1")

MAX_BATCH = 500


def sync_one(item: Any, seen: set[str]) -> tuple[str, str | None, str | None]:
    """Handle one transaction from the till: (outcome, txn_id, reason).

    outcome is "accepted", "duplicate" or "rejected". Each sale is saved on its own,
    so one bad sale never stops the others.
    """
    raw_id = item.get("txn_id") if isinstance(item, dict) else None
    shown_id = raw_id if isinstance(raw_id, str) else None      # what we echo if it is rejected
    try:
        if not isinstance(item, dict):
            raise RequestError("transaction must be an object")
        try:
            txn_id = str(uuid.UUID(str(raw_id)))
        except ValueError:
            raise RequestError("txn_id must be a UUID") from None

        # each txn_id is accepted once: a known id is a duplicate, whatever else it says
        if txn_id in seen or repository.find_transaction(txn_id) is not None:
            return "duplicate", txn_id, None

        result, lines, tenders = build_sale(txn_id, item, from_till=True)
        claimed = decimal_to_paise(parse_decimal(item.get("grand_total"), "grand_total"))
        if claimed != result["transaction"].grand_total:
            raise RequestError("totals do not match")

        try:
            repository.save_sale(result["transaction"], lines, tenders,
                                 result["approval"], synced_at=datetime.now())
        except IntegrityError:
            if repository.find_transaction(txn_id) is None:
                raise
            return "duplicate", txn_id, None     # another request saved it a moment ago
        seen.add(txn_id)
        return "accepted", txn_id, None
    except RequestError as error:
        return "rejected", shown_id, str(error)


@bp.post("/sync")
def sync() -> tuple[Response, int]:
    body = request.get_json(silent=True)
    if not isinstance(body, dict) or not isinstance(body.get("transactions"), list):
        raise RequestError("body must be a JSON object with a transactions list")
    items = body["transactions"]
    if not items:
        raise RequestError("transactions must not be empty")
    if len(items) > MAX_BATCH:
        raise RequestError(f"a batch can have at most {MAX_BATCH} transactions")

    accepted: list[str | None] = []
    duplicates: list[str | None] = []
    rejected: list[dict[str, str | None]] = []
    seen: set[str] = set()
    for item in items:
        outcome, txn_id, reason = sync_one(item, seen)
        if outcome == "accepted":
            accepted.append(txn_id)
        elif outcome == "duplicate":
            duplicates.append(txn_id)
        else:
            rejected.append({"txn_id": txn_id, "reason": reason})
    return jsonify(accepted=accepted, duplicates=duplicates, rejected=rejected), 200