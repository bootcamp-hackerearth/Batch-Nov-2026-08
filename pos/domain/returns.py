from pos.domain.models import ReturnLine, Transaction, TransactionLine
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from pos.domain.models import ReturnLine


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
