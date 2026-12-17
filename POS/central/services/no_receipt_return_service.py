
import uuid
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from pos.config import (
    STORE_ID,
    TILL_ID,
    NO_RECEIPT_DAILY_LIMIT_INR,
    NO_RECEIPT_MANAGER_APPROVAL_LIMIT_INR,
)
from pos.central.models.no_receipt_return import NoReceiptReturn
from pos.central.models.approval_log import ApprovalLog


class NoReceiptReturnValidationError(Exception):
    pass


class NoReceiptReturnLimitError(Exception):
    pass


class NoReceiptReturnApprovalError(Exception):
    pass


def create_no_receipt_return(
    db: Session,
    data: dict,
    manager_approval: dict | None = None,
):
    if not isinstance(data, dict):
        raise NoReceiptReturnValidationError("Invalid request body")

    mobile = data.get("mobile")

    if not isinstance(mobile, str) or not mobile.isdigit() or len(mobile) != 10:
        raise NoReceiptReturnValidationError("Enter a valid 10-digit mobile number")

    lines = data.get("lines")

    if not isinstance(lines, list) or not lines:
        raise NoReceiptReturnValidationError("At least one return line is required")

    business_date = date.today()
    return_id = str(uuid.uuid4())

    return_records = []
    total_refund = Decimal("0.00")

    for line_no, line in enumerate(lines, start=1):
        if not isinstance(line, dict):
            raise NoReceiptReturnValidationError("Each line must be an object")

        sku_id = line.get("sku_id")
        qty = line.get("qty")
        unit_price = line.get("unit_price")

        if not isinstance(sku_id, str) or not sku_id.strip():
            raise NoReceiptReturnValidationError("Invalid SKU")

        if isinstance(qty, bool) or not isinstance(qty, int) or qty <= 0:
            raise NoReceiptReturnValidationError("Quantity must be a positive integer")

        try:
            price = Decimal(str(unit_price))
        except (InvalidOperation, TypeError, ValueError):
            raise NoReceiptReturnValidationError("Invalid unit price")

        if not price.is_finite() or price <= 0:
            raise NoReceiptReturnValidationError("Unit price must be positive")

        refund = (price * qty).quantize(Decimal("0.01"))
        total_refund += refund

        return_records.append(
            NoReceiptReturn(
                return_id=return_id,
                line_no=line_no,
                mobile=mobile,
                sku_id=sku_id.strip(),
                qty_returned=qty,
                refund_amount=refund,
                store_id=STORE_ID,
                till_id=TILL_ID,
                business_date=business_date,
                created_at=datetime.now(),
            )
        )

    previous_total = db.scalar(
        select(func.coalesce(func.sum(NoReceiptReturn.refund_amount), 0)).where(
            NoReceiptReturn.mobile == mobile,
            NoReceiptReturn.business_date == business_date,
            NoReceiptReturn.store_id == STORE_ID,
        )
    )

    previous_total = Decimal(str(previous_total))
    daily_limit = Decimal(str(NO_RECEIPT_DAILY_LIMIT_INR))

    if previous_total + total_refund > daily_limit:
        raise NoReceiptReturnLimitError("Daily no-receipt return limit reached")

    approval_limit = Decimal(str(NO_RECEIPT_MANAGER_APPROVAL_LIMIT_INR))

    if total_refund > approval_limit and not manager_approval:
        raise NoReceiptReturnApprovalError("Manager PIN approval is required")

    db.add_all(return_records)
    db.flush()
    if manager_approval:
        db.add(
            ApprovalLog(
            txn_id=None,
            return_id=return_id,
            action="return_no_receipt",
            manager_id=manager_approval["manager_id"],
            reason_code="NO_RECEIPT_RETURN_OVER_1000",
            created_at=datetime.now(),
            )
        )

    db.flush()

    return {
        "return_id": return_id,
        "refund_amount": str(total_refund.quantize(Decimal("0.01"))),
        "mobile": mobile,
    }
