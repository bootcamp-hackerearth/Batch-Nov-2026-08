import re
from datetime import datetime,date
from decimal import Decimal, ROUND_HALF_UP

from pos.domain.models import (
    NoReceiptReturn,
    ReturnLine,
    Transaction,
    TransactionLine,
)


def calculate_refund_amount(
    original_line_total: int,
    original_quantity: int,
    qty_returned: int,
) -> int:
    """
    Calculate the refund for returned quantities.

    All monetary amounts are in paise.
    """
    if original_quantity <= 0:
        raise ValueError("Original quantity must be greater than zero.")

    if qty_returned <= 0:
        raise ValueError("Returned quantity must be greater than zero.")

    if qty_returned > original_quantity:
        raise ValueError("Returned quantity cannot exceed original quantity.")

    refund = (
        Decimal(original_line_total)
        * Decimal(qty_returned)
        / Decimal(original_quantity)
    )

    return int(refund.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def validate_return_window(
    sale_business_date: date,
    return_business_date: date,
) -> None:
    """Allow returns only within 30 days of the original sale."""

    if return_business_date < sale_business_date:
        raise ValueError("Return date cannot be before the sale date.")

    days_since_sale = (
        return_business_date - sale_business_date
    ).days

    if days_since_sale > 30:
        raise ValueError("Return window has expired. Returns are allowed within 30 days.")

def create_return_line(
    return_id: str,
    original_txn_id: str,
    line_no: int,
    original_line_total: int,
    original_quantity: int,
    qty_returned: int,
) -> ReturnLine:
    """Create a return-line record with its calculated refund."""

    refund_amount = calculate_refund_amount(
        original_line_total,
        original_quantity,
        qty_returned,
    )

    return ReturnLine(
        return_id=return_id,
        original_txn_id=original_txn_id,
        line_no=line_no,
        qty_returned=qty_returned,
        refund_amount=refund_amount,
        created_at=datetime.now(),
    )

from pos.domain.models import Transaction, TransactionLine


def validate_return_receipt(
    original_transaction: Transaction | None,
    original_txn_id: str,
    original_lines: list[TransactionLine],
) -> None:
    """
    Validate that a return references an existing original receipt.
    """

    if original_transaction is None:
        raise ValueError("Original transaction receipt not found.")

    if original_transaction.txn_id != original_txn_id:
        raise ValueError("Transaction ID does not match the receipt.")

    if not original_lines:
        raise ValueError("Original receipt has no transaction lines.")

    for line in original_lines:
        if line.txn_id != original_txn_id:
            raise ValueError("Return line does not belong to the original receipt.")

def create_no_receipt_return(
    return_id: str,
    customer_mobile: str,
    sku_id: str,
    qty_returned: int,
    refund_amount: int,
    till_id: str | None = None,
business_date: date | None = None,
) -> NoReceiptReturn:
    """
    Create a return without a receipt.

    Customer identification through a valid mobile number is mandatory.
    """

    if not customer_mobile:
        raise ValueError("Customer mobile number is required.")

    mobile = customer_mobile.strip()

    # Validate a 10-digit Indian mobile number.
    if not re.fullmatch(r"[6-9]\d{9}", mobile):
        raise ValueError("Enter a valid 10-digit mobile number.")

    if not sku_id.strip():
        raise ValueError("Product SKU is required.")

    if qty_returned <= 0:
        raise ValueError("Returned quantity must be greater than zero.")

    if refund_amount < 0:
        raise ValueError("Refund amount cannot be negative.")

    return NoReceiptReturn(
        return_id=return_id,
        customer_mobile=mobile,
        sku_id=sku_id,
        qty_returned=qty_returned,
        refund_amount=refund_amount,
        created_at=datetime.now(),
        till_id=till_id,
        business_date=business_date
    )
def validate_no_receipt_return_limits(
    customer_mobile: str,
    refund_amount: int,
    business_date: date,
    previous_returns: list[NoReceiptReturn],
    manager_approved: bool = False,
) -> None:
    """
    Enforce no-receipt return limits.

    Maximum daily refund: ₹2,000 (200000 paise).
    Manager approval required for an individual refund above
    ₹1,000 (100000 paise).
    """

    DAILY_LIMIT_PAISE = 200000
    MANAGER_APPROVAL_LIMIT_PAISE = 100000

    if refund_amount < 0:
        raise ValueError("Refund amount cannot be negative.")

    if refund_amount > MANAGER_APPROVAL_LIMIT_PAISE:
        if not manager_approved:
            raise ValueError(
                "Manager approval required for refunds above ₹1,000."
            )

    daily_total = sum(
        item.refund_amount
        for item in previous_returns
        if item.customer_mobile == customer_mobile
        and item.business_date == business_date
    )

    if daily_total + refund_amount > DAILY_LIMIT_PAISE:
        raise ValueError(
            "Daily no-receipt return limit of ₹2,000 exceeded."
        )