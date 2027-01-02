
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from datetime import date, datetime, timedelta
from uuid import uuid4

from pos.central.models import (
    Txn,
    TxnLine,
    Tender,
    ApprovalLog,
    ReturnLine,
    NoReceiptReturn,
    Product
)

from pos.central.extensions import db


# ==================================================
# CUSTOM EXCEPTIONS
# ==================================================

class TransactionValidationError(Exception):
    """Raised when transaction input is invalid."""


class TenderMismatchError(Exception):
    """Raised when tender total differs from grand total."""


class ReturnValidationError(Exception):
    """Raised when a receipt return violates a business rule."""


class NoReceiptReturnLimitError(Exception):
    """Raised when the daily no-receipt return limit is exceeded."""


class NoReceiptReturnApprovalError(Exception):
    """Raised when manager approval is required."""


# ==================================================
# CONSTANTS
# ==================================================

ALLOWED_TAX_RATES = {5, 12, 18, 28}

ALLOWED_TENDER_METHODS = {
    "cash",
    "card",
    "upi",
    "gift_card",
}

LINE_DISCOUNT_LIMIT = Decimal("10")
TOTAL_DISCOUNT_LIMIT = Decimal("15")

TWO_PLACES = Decimal("0.01")


# ==================================================
# DECIMAL CONVERSION
# ==================================================

def to_decimal(value, field_name):
    """Convert a value to Decimal safely."""

    if isinstance(value, bool):
        raise TransactionValidationError(
            f"{field_name} must be a number"
        )

    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise TransactionValidationError(
            f"{field_name} must be a valid number"
        )

    if not result.is_finite():
        raise TransactionValidationError(
            f"{field_name} must be finite"
        )

    return result


def money_round(value):
    """Round monetary values to two decimal places."""

    return Decimal(str(value)).quantize(
        TWO_PLACES,
        rounding=ROUND_HALF_UP
    )


# ==================================================
# PRODUCT CATALOGUE PRICE VALIDATION
# ==================================================

def apply_catalogue_prices(lines):
    """
    Replace submitted prices and tax rates with
    trusted values from the product catalogue.
    """

    if not isinstance(lines, list):
        raise TransactionValidationError(
            "lines must be a list"
        )

    verified_lines = []

    for line in lines:

        if not isinstance(line, dict):
            raise TransactionValidationError(
                "Each transaction line must be an object"
            )

        sku_id = line.get("sku_id")

        if not isinstance(sku_id, str) or not sku_id.strip():
            raise TransactionValidationError(
                "sku_id must be a non-empty string"
            )

        product = db.session.get(Product, sku_id.strip())

        if product is None or not product.is_active:
            raise TransactionValidationError(
                f"Product {sku_id} not found or inactive"
            )

        verified_line = {
            **line,
            "sku_id": product.sku_id,
            "unit_price": product.unit_price,
            "tax_rate": product.tax_rate
        }

        verified_lines.append(verified_line)

    return verified_lines


# ==================================================
# TRANSACTION VALIDATION
# ==================================================

def validate_transaction_payload(data):
    """Validate open or completed transaction request data."""

    if not isinstance(data, dict):
        raise TransactionValidationError(
            "Request body must be a JSON object"
        )

    status = data.get("status", "completed")

    if status not in {"open", "completed"}:
        raise TransactionValidationError(
            "status must be open or completed"
        )

    required_fields = [
        "store_id",
        "till_id",
        "cashier_id",
        "business_date",
        "lines",
    ]

    for field in required_fields:
        if field not in data:
            raise TransactionValidationError(
                f"Missing required field: {field}"
            )

    for field in ["store_id", "till_id", "cashier_id"]:
        if not isinstance(data[field], str) or not data[field].strip():
            raise TransactionValidationError(
                f"{field} must be a non-empty string"
            )

    if "offline" in data and not isinstance(data["offline"], bool):
        raise TransactionValidationError(
            "offline must be true or false"
        )

    if not isinstance(data["lines"], list) or not data["lines"]:
        raise TransactionValidationError(
            "At least one transaction line is required"
        )

    tenders = data.get("tenders", [])

    if not isinstance(tenders, list):
        raise TransactionValidationError(
            "tenders must be a list"
        )

    if status == "completed" and not tenders:
        raise TransactionValidationError(
            "At least one tender is required for a completed transaction"
        )

    if status == "open" and tenders:
        raise TransactionValidationError(
            "Open transactions cannot contain payment tenders"
        )

    line_numbers = set()

    for line in data["lines"]:

        if not isinstance(line, dict):
            raise TransactionValidationError(
                "Each transaction line must be an object"
            )

        required_line_fields = [
            "line_no",
            "sku_id",
            "qty",
            "unit_price",
            "line_discount_pct",
            "tax_rate",
        ]

        for field in required_line_fields:
            if field not in line:
                raise TransactionValidationError(
                    f"Missing line field: {field}"
                )

        line_no = line["line_no"]
        qty = line["qty"]
        tax_rate = line["tax_rate"]

        if (
            not isinstance(line_no, int)
            or isinstance(line_no, bool)
            or line_no < 1
        ):
            raise TransactionValidationError(
                "line_no must be a positive integer"
            )

        if line_no in line_numbers:
            raise TransactionValidationError(
                "Duplicate line_no"
            )

        line_numbers.add(line_no)

        if (
            not isinstance(qty, int)
            or isinstance(qty, bool)
            or qty < 1
        ):
            raise TransactionValidationError(
                "qty must be a positive integer"
            )

        if (
            not isinstance(tax_rate, int)
            or isinstance(tax_rate, bool)
            or tax_rate not in ALLOWED_TAX_RATES
        ):
            raise TransactionValidationError(
                "Invalid tax rate"
            )

        if not isinstance(line["sku_id"], str) or not line["sku_id"].strip():
            raise TransactionValidationError(
                "sku_id must be a non-empty string"
            )

        unit_price = to_decimal(
            line["unit_price"],
            "unit_price"
        )

        discount_pct = to_decimal(
            line["line_discount_pct"],
            "line_discount_pct"
        )

        if unit_price <= 0:
            raise TransactionValidationError(
                "unit_price must be greater than zero"
            )

        if not Decimal("0") <= discount_pct <= Decimal("100"):
            raise TransactionValidationError(
                "Discount must be between 0 and 100"
            )

    tender_sequences = set()

    for tender in tenders:

        if not isinstance(tender, dict):
            raise TransactionValidationError(
                "Each tender must be an object"
            )

        for field in ["seq", "method", "amount"]:
            if field not in tender:
                raise TransactionValidationError(
                    f"Missing tender field: {field}"
                )

        seq = tender["seq"]

        if (
            not isinstance(seq, int)
            or isinstance(seq, bool)
            or seq < 1
        ):
            raise TransactionValidationError(
                "Tender seq must be a positive integer"
            )

        if seq in tender_sequences:
            raise TransactionValidationError(
                "Duplicate tender sequence"
            )

        tender_sequences.add(seq)

        if tender["method"] not in ALLOWED_TENDER_METHODS:
            raise TransactionValidationError(
                "Unsupported tender method"
            )

        amount = to_decimal(
            tender["amount"],
            "tender amount"
        )

        if amount <= 0:
            raise TransactionValidationError(
                "Tender amount must be greater than zero"
            )

        if tender["method"] in {"card", "upi", "gift_card"}:

            reference = tender.get("reference")

            if not isinstance(reference, str) or not reference.strip():
                raise TransactionValidationError(
                    f"{tender['method']} requires a reference"
                )

    return True


# ==================================================
# TRANSACTION TOTAL CALCULATION
# ==================================================

def calculate_transaction_totals(lines):
    """
    Calculate subtotal, discount, tax and grand total.

    Prices are tax-exclusive.
    Tax is added on top of the discounted selling price.
    """

    subtotal = Decimal("0.00")
    discount_total = Decimal("0.00")
    tax_total = Decimal("0.00")
    grand_total = Decimal("0.00")

    requires_manager_approval = False

    calculated_lines = []

    for line in lines:

        qty = line["qty"]

        unit_price = to_decimal(
            line["unit_price"],
            "unit_price"
        )

        discount_pct = to_decimal(
            line["line_discount_pct"],
            "line_discount_pct"
        )

        tax_rate = line["tax_rate"]

        gross_amount = money_round(
            unit_price * qty
        )

        discount_amount = money_round(
            gross_amount * discount_pct / Decimal("100")
        )

        line_total = money_round(
            gross_amount - discount_amount
        )

        tax_amount = money_round(
            line_total
            * Decimal(tax_rate)
            / Decimal("100")
        )

        final_line_total = money_round(
            line_total + tax_amount
        )

        subtotal += gross_amount
        discount_total += discount_amount
        tax_total += tax_amount
        grand_total += final_line_total

        if discount_pct > LINE_DISCOUNT_LIMIT:
            requires_manager_approval = True

        calculated_lines.append({
            **line,
            "gross_amount": gross_amount,
            "discount_amount": discount_amount,
            "line_total": line_total,
            "tax_amount": tax_amount,
            "final_line_total": final_line_total,
        })

    subtotal = money_round(subtotal)
    discount_total = money_round(discount_total)
    tax_total = money_round(tax_total)
    grand_total = money_round(grand_total)

    if subtotal > 0:

        total_discount_pct = (
            discount_total / subtotal
        ) * Decimal("100")

        if total_discount_pct > TOTAL_DISCOUNT_LIMIT:
            requires_manager_approval = True

    else:
        total_discount_pct = Decimal("0")

    return {
        "subtotal": subtotal,
        "discount_total": discount_total,
        "tax_total": tax_total,
        "grand_total": grand_total,
        "total_discount_pct": total_discount_pct,
        "requires_manager_approval": requires_manager_approval,
        "lines": calculated_lines,
    }


# ==================================================
# TENDER VALIDATION
# ==================================================

def validate_tenders(tenders, grand_total):
    """Check whether tender amounts equal grand total."""

    tender_total = sum(
        (
            to_decimal(tender["amount"], "tender amount")
            for tender in tenders
        ),
        Decimal("0.00")
    )

    tender_total = money_round(tender_total)

    if tender_total != grand_total:
        raise TenderMismatchError(
            f"Tender total {tender_total} does not match "
            f"grand total {grand_total}"
        )

    return True


# ==================================================
# SAVE TRANSACTION
# ==================================================

def save_transaction(txn_id, data, totals, manager_approval=None):
    """Save an open or completed transaction and related records."""

    status = data.get("status", "completed")
    offline = data.get("offline", False)

    transaction = Txn(
        txn_id=txn_id,
        store_id=data["store_id"],
        till_id=data["till_id"],
        cashier_id=data["cashier_id"],
        business_date=date.fromisoformat(data["business_date"]),
        status=status,
        subtotal=totals["subtotal"],
        discount_total=totals["discount_total"],
        tax_total=totals["tax_total"],
        grand_total=totals["grand_total"],
        offline=offline,
        synced_at=(
            datetime.utcnow()
            if status == "completed" and not offline
            else None
        ),
    )

    db.session.add(transaction)
    db.session.flush()

    for line in totals["lines"]:

        db.session.add(
            TxnLine(
                txn_id=txn_id,
                line_no=line["line_no"],
                sku_id=line["sku_id"],
                qty=line["qty"],
                unit_price=to_decimal(
                    line["unit_price"],
                    "unit_price"
                ),
                line_discount_pct=to_decimal(
                    line["line_discount_pct"],
                    "line_discount_pct"
                ),
                tax_rate=line["tax_rate"],
                line_total=line["line_total"],
            )
        )

    for tender in data.get("tenders", []):

        db.session.add(
            Tender(
                txn_id=txn_id,
                seq=tender["seq"],
                method=tender["method"],
                amount=to_decimal(
                    tender["amount"],
                    "tender amount"
                ),
                reference=tender.get("reference"),
            )
        )

    if manager_approval:

        db.session.add(
            ApprovalLog(
                id=str(uuid4()),
                txn_id=txn_id,
                action="discount_override",
                manager_id=manager_approval["manager_id"],
                reason_code=manager_approval["reason_code"],
            )
        )

    try:
        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return transaction


# ==================================================
# RECEIPT RETURN
# ==================================================

def create_receipt_return(txn_id, data):
    """Create a return against an existing transaction."""

    if not isinstance(data, dict):
        raise TransactionValidationError(
            "Request body must be a JSON object"
        )

    lines = data.get("lines")
    refund_tender = data.get("refund_tender")

    if not isinstance(lines, list) or not lines:
        raise TransactionValidationError(
            "At least one return line is required"
        )

    if not isinstance(refund_tender, dict):
        raise TransactionValidationError(
            "refund_tender must be an object"
        )

    method = refund_tender.get("method")

    if method not in ALLOWED_TENDER_METHODS:
        raise TransactionValidationError(
            "Invalid refund tender method"
        )

    transaction = db.session.get(Txn, txn_id)

    if transaction is None:
        raise LookupError("Transaction not found")

    if transaction.status not in {"completed", "partially_returned"}:
        raise ReturnValidationError(
            "Transaction is not eligible for return"
        )

    age_days = (date.today() - transaction.business_date).days

    if age_days < 0 or age_days > 30:
        raise ReturnValidationError(
            "Receipt return is allowed only within 30 days"
        )

    seen_line_numbers = set()
    return_id = str(uuid4())
    refund_amount = Decimal("0.00")
    requested_quantities = {}

    previous_returned_quantities = {}

    for original_line in transaction.lines:

        previous_qty = (
            db.session.query(
                db.func.coalesce(
                    db.func.sum(ReturnLine.qty_returned),
                    0
                )
            )
            .filter_by(
                original_txn_id=txn_id,
                line_no=original_line.line_no
            )
            .scalar()
        )

        previous_returned_quantities[
            original_line.line_no
        ] = previous_qty

    for item in lines:

        if not isinstance(item, dict):
            raise TransactionValidationError(
                "Each return line must be an object"
            )

        line_no = item.get("line_no")
        qty = item.get("qty")

        if (
            not isinstance(line_no, int)
            or isinstance(line_no, bool)
            or line_no < 1
        ):
            raise TransactionValidationError(
                "line_no must be a positive integer"
            )

        if (
            not isinstance(qty, int)
            or isinstance(qty, bool)
            or qty < 1
        ):
            raise TransactionValidationError(
                "Return quantity must be a positive integer"
            )

        if line_no in seen_line_numbers:
            raise TransactionValidationError(
                "Duplicate return line number"
            )

        seen_line_numbers.add(line_no)

        original_line = db.session.get(
            TxnLine,
            (txn_id, line_no)
        )

        if original_line is None:
            raise ReturnValidationError(
                f"Original transaction line {line_no} not found"
            )

        already_returned = previous_returned_quantities.get(
            line_no,
            0
        )

        remaining_qty = original_line.qty - already_returned

        if qty > remaining_qty:
            raise ReturnValidationError(
                f"Return quantity exceeds remaining quantity "
                f"for line {line_no}"
            )

        line_refund = money_round(
            original_line.line_total
            * Decimal(qty)
            / Decimal(original_line.qty)
        )

        refund_amount += line_refund
        requested_quantities[line_no] = qty

        db.session.add(
            ReturnLine(
                return_id=return_id,
                original_txn_id=txn_id,
                line_no=line_no,
                qty_returned=qty,
                refund_amount=line_refund,
            )
        )

    all_lines_returned = True

    for original_line in transaction.lines:

        previous_qty = previous_returned_quantities.get(
            original_line.line_no,
            0
        )

        current_return_qty = requested_quantities.get(
            original_line.line_no,
            0
        )

        total_returned = previous_qty + current_return_qty

        if total_returned < original_line.qty:
            all_lines_returned = False
            break

    transaction.status = (
        "returned"
        if all_lines_returned
        else "partially_returned"
    )

    try:
        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return {
        "return_id": return_id,
        "refund_amount": money_round(refund_amount),
    }


# ==================================================
# NO-RECEIPT RETURN
# ==================================================

def create_no_receipt_return(
    data,
    manager_approval=None,
    processed_by=None
):
    """Create a no-receipt return and enforce daily limits."""

    if not isinstance(data, dict):
        raise TransactionValidationError(
            "Request body must be a JSON object"
        )

    # Employee ID is required for audit tracking.
    if not isinstance(processed_by, str) or not processed_by.strip():
        raise TransactionValidationError(
            "Authenticated employee ID is required"
        )

    # Validate mobile number.
    mobile = data.get("mobile")

    if (
        not isinstance(mobile, str)
        or len(mobile) != 10
        or not mobile.isdigit()
        or mobile[0] not in "6789"
    ):
        raise TransactionValidationError(
            "Mobile must be a valid 10-digit Indian mobile number"
        )

    # Validate store and till information.
    store_id = data.get("store_id")
    till_id = data.get("till_id")
    business_date_value = data.get("business_date")

    if not isinstance(store_id, str) or not store_id.strip():
        raise TransactionValidationError(
            "store_id is required"
        )

    if not isinstance(till_id, str) or not till_id.strip():
        raise TransactionValidationError(
            "till_id is required"
        )

    if not isinstance(business_date_value, str):
        raise TransactionValidationError(
            "business_date must be in YYYY-MM-DD format"
        )

    try:
        business_date = date.fromisoformat(business_date_value)

    except ValueError:
        raise TransactionValidationError(
            "Invalid business_date. Use YYYY-MM-DD format"
        )

    lines = data.get("lines")

    if not isinstance(lines, list) or not lines:
        raise TransactionValidationError(
            "At least one return line is required"
        )

    return_id = str(uuid4())
    refund_amount = Decimal("0.00")
    return_records = []

    # Record the authenticated employee and approver.
    approved_by = None

    if manager_approval:
        approved_by = manager_approval.get("manager_id")

        if not isinstance(approved_by, str) or not approved_by.strip():
            raise TransactionValidationError(
                "Invalid manager approval identity"
            )

    for line_no, item in enumerate(lines, start=1):

        if not isinstance(item, dict):
            raise TransactionValidationError(
                "Each return line must be an object"
            )

        sku_id = item.get("sku_id")
        qty = item.get("qty")

        if not isinstance(sku_id, str) or not sku_id.strip():
            raise TransactionValidationError(
                "sku_id must be a non-empty string"
            )

        if (
            not isinstance(qty, int)
            or isinstance(qty, bool)
            or qty < 1
        ):
            raise TransactionValidationError(
                "qty must be a positive integer"
            )

        unit_price = to_decimal(
            item.get("unit_price"),
            "unit_price"
        )

        if unit_price <= 0:
            raise TransactionValidationError(
                "unit_price must be greater than zero"
            )

        line_refund = money_round(unit_price * qty)
        refund_amount += line_refund

        return_records.append(
            NoReceiptReturn(
                return_id=return_id,
                line_no=line_no,
                mobile=mobile,
                sku_id=sku_id.strip(),
                qty_returned=qty,
                refund_amount=line_refund,
                store_id=store_id.strip(),
                till_id=till_id.strip(),
                business_date=business_date,
                processed_by=processed_by.strip(),
                approved_by=approved_by,
            )
        )

    refund_amount = money_round(refund_amount)

    # Calculate this mobile number's returns for today.
    today = date.today()

    start_of_day = datetime.combine(
        today,
        datetime.min.time()
    )

    start_of_next_day = datetime.combine(
        today + timedelta(days=1),
        datetime.min.time()
    )

    previous_total = (
        db.session.query(
            db.func.coalesce(
                db.func.sum(NoReceiptReturn.refund_amount),
                0
            )
        )
        .filter(
            NoReceiptReturn.mobile == mobile,
            NoReceiptReturn.created_at >= start_of_day,
            NoReceiptReturn.created_at < start_of_next_day,
        )
        .scalar()
    )

    previous_total = to_decimal(
        previous_total,
        "previous return total"
    )

    if previous_total + refund_amount > Decimal("2000.00"):
        raise NoReceiptReturnLimitError(
            "Daily no-receipt return limit of Rs. 2000 exceeded"
        )

    # Returns above Rs. 1000 require manager approval.
    if refund_amount > Decimal("1000.00"):

        if not manager_approval:
            raise NoReceiptReturnApprovalError(
                "Manager approval required for returns above Rs. 1000"
            )

    try:
        db.session.add_all(return_records)

        if manager_approval:

            db.session.add(
                ApprovalLog(
                    id=str(uuid4()),
                    txn_id=None,
                    action="return_no_receipt",
                    manager_id=approved_by,
                    reason_code="no_receipt_return_over_1000",
                )
            )

        db.session.commit()

    except Exception:
        db.session.rollback()
        raise

    return {
        "return_id": return_id,
        "refund_amount": str(refund_amount),
        "mobile": mobile,
        "processed_by": processed_by.strip(),
        "approved_by": approved_by,
    }
