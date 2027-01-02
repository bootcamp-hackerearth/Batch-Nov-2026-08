from copy import deepcopy
from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest

from pos.central.extensions import db
from pos.central.services.transaction_service import (
    TransactionValidationError,
    TenderMismatchError,
    ReturnValidationError,
    NoReceiptReturnLimitError,
    NoReceiptReturnApprovalError,
    to_decimal,
    money_round,
    apply_catalogue_prices,
    validate_transaction_payload,
    calculate_transaction_totals,
    validate_tenders,
    save_transaction,
    create_receipt_return,
    create_no_receipt_return,
)


# ==================================================
# TEST DATA HELPERS
# ==================================================

def valid_transaction_payload():
    return {
        "store_id": "STORE001",
        "till_id": "TILL001",
        "cashier_id": "CASHIER001",
        "business_date": date.today().isoformat(),
        "offline": False,
        "status": "completed",
        "lines": [
            {
                "line_no": 1,
                "sku_id": "SKU001",
                "qty": 1,
                "unit_price": "100.00",
                "line_discount_pct": "0",
                "tax_rate": 5
            }
        ],
        "tenders": [
            {
                "seq": 1,
                "method": "cash",
                "amount": "105.00"
            }
        ]
    }


def valid_calculation_lines():
    return [
        {
            "line_no": 1,
            "sku_id": "SKU001",
            "qty": 1,
            "unit_price": "100.00",
            "line_discount_pct": "0",
            "tax_rate": 5
        }
    ]


def create_saved_transaction():
    txn_id = str(uuid4())
    payload = valid_transaction_payload()

    totals = calculate_transaction_totals(
        payload["lines"]
    )

    transaction = save_transaction(
        txn_id,
        payload,
        totals
    )

    return transaction


def valid_no_receipt_payload(
    mobile="9876543210",
    unit_price="500.00",
    qty=1
):
    return {
        "mobile": mobile,
        "store_id": "STORE001",
        "till_id": "TILL001",
        "business_date": date.today().isoformat(),
        "lines": [
            {
                "sku_id": "SKU001",
                "qty": qty,
                "unit_price": unit_price
            }
        ]
    }


# ==================================================
# DECIMAL CONVERSION TESTS
# ==================================================

def test_to_decimal_integer():
    result = to_decimal(100, "amount")

    assert result == Decimal("100")


def test_to_decimal_string():
    result = to_decimal("125.50", "amount")

    assert result == Decimal("125.50")


def test_to_decimal_float():
    result = to_decimal(25.75, "amount")

    assert result == Decimal("25.75")


@pytest.mark.parametrize(
    "value",
    [
        True,
        False
    ]
)
def test_to_decimal_rejects_boolean(value):
    with pytest.raises(TransactionValidationError):
        to_decimal(value, "amount")


@pytest.mark.parametrize(
    "value",
    [
        "invalid",
        "abc",
        None,
        ""
    ]
)
def test_to_decimal_rejects_invalid_values(value):
    with pytest.raises(TransactionValidationError):
        to_decimal(value, "amount")


@pytest.mark.parametrize(
    "value",
    [
        "NaN",
        "Infinity",
        "-Infinity"
    ]
)
def test_to_decimal_rejects_non_finite_values(value):
    with pytest.raises(TransactionValidationError):
        to_decimal(value, "amount")


# ==================================================
# MONEY ROUNDING TESTS
# ==================================================

def test_money_round_two_decimal_places():
    assert money_round(Decimal("10.125")) == Decimal("10.13")


def test_money_round_rounds_down():
    assert money_round(Decimal("10.124")) == Decimal("10.12")


def test_money_round_rounds_half_up():
    assert money_round(Decimal("1.005")) == Decimal("1.01")


def test_money_round_zero():
    assert money_round(Decimal("0")) == Decimal("0.00")


# ==================================================
# CATALOGUE PRICE TESTS
# ==================================================

def test_apply_catalogue_prices_uses_database_values(app):
    lines = [
        {
            "line_no": 1,
            "sku_id": "SKU001",
            "qty": 1,
            "unit_price": "1.00",
            "line_discount_pct": "0",
            "tax_rate": 28
        }
    ]

    with app.app_context():
        result = apply_catalogue_prices(lines)

    assert result[0]["unit_price"] == Decimal("100.00")
    assert result[0]["tax_rate"] == 5


def test_apply_catalogue_prices_rejects_missing_product(app):
    lines = [
        {
            "sku_id": "UNKNOWN_SKU"
        }
    ]

    with app.app_context():
        with pytest.raises(
            TransactionValidationError,
            match="not found or inactive"
        ):
            apply_catalogue_prices(lines)


def test_apply_catalogue_prices_rejects_non_list(app):
    with pytest.raises(
        TransactionValidationError,
        match="lines must be a list"
    ):
        apply_catalogue_prices("invalid")


def test_apply_catalogue_prices_rejects_non_object_line(app):
    with pytest.raises(
        TransactionValidationError,
        match="Each transaction line must be an object"
    ):
        apply_catalogue_prices(["invalid"])


def test_apply_catalogue_prices_rejects_empty_sku(app):
    lines = [
        {
            "sku_id": " "
        }
    ]

    with app.app_context():
        with pytest.raises(
            TransactionValidationError,
            match="sku_id must be a non-empty string"
        ):
            apply_catalogue_prices(lines)


# ==================================================
# TRANSACTION PAYLOAD VALIDATION
# ==================================================

def test_valid_transaction_payload():
    assert validate_transaction_payload(
        valid_transaction_payload()
    ) is True


def test_invalid_transaction_body():
    with pytest.raises(
        TransactionValidationError,
        match="Request body must be a JSON object"
    ):
        validate_transaction_payload([])


def test_missing_required_transaction_field():
    payload = valid_transaction_payload()
    del payload["store_id"]

    with pytest.raises(
        TransactionValidationError,
        match="Missing required field"
    ):
        validate_transaction_payload(payload)


def test_invalid_transaction_status():
    payload = valid_transaction_payload()
    payload["status"] = "cancelled"

    with pytest.raises(
        TransactionValidationError,
        match="status must be open or completed"
    ):
        validate_transaction_payload(payload)


def test_empty_store_id():
    payload = valid_transaction_payload()
    payload["store_id"] = " "

    with pytest.raises(
        TransactionValidationError,
        match="store_id must be a non-empty string"
    ):
        validate_transaction_payload(payload)


def test_invalid_offline_value():
    payload = valid_transaction_payload()
    payload["offline"] = "yes"

    with pytest.raises(
        TransactionValidationError,
        match="offline must be true or false"
    ):
        validate_transaction_payload(payload)


def test_empty_transaction_lines():
    payload = valid_transaction_payload()
    payload["lines"] = []

    with pytest.raises(
        TransactionValidationError,
        match="At least one transaction line is required"
    ):
        validate_transaction_payload(payload)


def test_invalid_tenders_type():
    payload = valid_transaction_payload()
    payload["tenders"] = "cash"

    with pytest.raises(
        TransactionValidationError,
        match="tenders must be a list"
    ):
        validate_transaction_payload(payload)


def test_completed_transaction_requires_tender():
    payload = valid_transaction_payload()
    payload["tenders"] = []

    with pytest.raises(
        TransactionValidationError,
        match="At least one tender is required"
    ):
        validate_transaction_payload(payload)


def test_open_transaction_cannot_have_tenders():
    payload = valid_transaction_payload()
    payload["status"] = "open"

    with pytest.raises(
        TransactionValidationError,
        match="Open transactions cannot contain payment tenders"
    ):
        validate_transaction_payload(payload)


def test_valid_open_transaction_without_tenders():
    payload = valid_transaction_payload()
    payload["status"] = "open"
    payload["tenders"] = []

    assert validate_transaction_payload(payload) is True


def test_duplicate_transaction_line_number():
    payload = valid_transaction_payload()
    payload["lines"].append(
        deepcopy(payload["lines"][0])
    )

    with pytest.raises(
        TransactionValidationError,
        match="Duplicate line_no"
    ):
        validate_transaction_payload(payload)


@pytest.mark.parametrize(
    "line_no",
    [
        0,
        -1,
        True,
        "1"
    ]
)
def test_invalid_line_number(line_no):
    payload = valid_transaction_payload()
    payload["lines"][0]["line_no"] = line_no

    with pytest.raises(TransactionValidationError):
        validate_transaction_payload(payload)


@pytest.mark.parametrize(
    "qty",
    [
        0,
        -1,
        True,
        "1"
    ]
)
def test_invalid_quantity(qty):
    payload = valid_transaction_payload()
    payload["lines"][0]["qty"] = qty

    with pytest.raises(TransactionValidationError):
        validate_transaction_payload(payload)


@pytest.mark.parametrize(
    "tax_rate",
    [
        0,
        7,
        10,
        30,
        True,
        "5"
    ]
)
def test_invalid_tax_rate(tax_rate):
    payload = valid_transaction_payload()
    payload["lines"][0]["tax_rate"] = tax_rate

    with pytest.raises(
        TransactionValidationError,
        match="Invalid tax rate"
    ):
        validate_transaction_payload(payload)


def test_invalid_unit_price():
    payload = valid_transaction_payload()
    payload["lines"][0]["unit_price"] = "0"

    with pytest.raises(
        TransactionValidationError,
        match="unit_price must be greater than zero"
    ):
        validate_transaction_payload(payload)


@pytest.mark.parametrize(
    "discount",
    [
        "-1",
        "101"
    ]
)
def test_invalid_discount_percentage(discount):
    payload = valid_transaction_payload()
    payload["lines"][0]["line_discount_pct"] = discount

    with pytest.raises(
        TransactionValidationError,
        match="Discount must be between 0 and 100"
    ):
        validate_transaction_payload(payload)


def test_duplicate_tender_sequence():
    payload = valid_transaction_payload()
    payload["tenders"].append(
        deepcopy(payload["tenders"][0])
    )

    with pytest.raises(
        TransactionValidationError,
        match="Duplicate tender sequence"
    ):
        validate_transaction_payload(payload)


def test_invalid_tender_method():
    payload = valid_transaction_payload()
    payload["tenders"][0]["method"] = "cheque"

    with pytest.raises(
        TransactionValidationError,
        match="Unsupported tender method"
    ):
        validate_transaction_payload(payload)


def test_tender_amount_must_be_positive():
    payload = valid_transaction_payload()
    payload["tenders"][0]["amount"] = "0"

    with pytest.raises(
        TransactionValidationError,
        match="Tender amount must be greater than zero"
    ):
        validate_transaction_payload(payload)


@pytest.mark.parametrize(
    "method",
    [
        "card",
        "upi",
        "gift_card"
    ]
)
def test_non_cash_tender_requires_reference(method):
    payload = valid_transaction_payload()
    payload["tenders"][0]["method"] = method

    with pytest.raises(
        TransactionValidationError,
        match="requires a reference"
    ):
        validate_transaction_payload(payload)


def test_non_cash_tender_with_reference_is_valid():
    payload = valid_transaction_payload()
    payload["tenders"][0]["method"] = "upi"
    payload["tenders"][0]["reference"] = "UPI123456"

    assert validate_transaction_payload(payload) is True


# ==================================================
# TRANSACTION CALCULATION TESTS
# ==================================================

def test_transaction_calculation():
    lines = [
        {
            "line_no": 1,
            "sku_id": "SKU001",
            "qty": 2,
            "unit_price": 1180,
            "line_discount_pct": 10,
            "tax_rate": 18,
        }
    ]

    result = calculate_transaction_totals(lines)

    assert result["subtotal"] == Decimal("2360.00")
    assert result["discount_total"] == Decimal("236.00")
    assert result["tax_total"] == Decimal("382.32")
    assert result["grand_total"] == Decimal("2506.32")


def test_transaction_calculation_without_discount():
    result = calculate_transaction_totals(
        valid_calculation_lines()
    )

    assert result["subtotal"] == Decimal("100.00")
    assert result["discount_total"] == Decimal("0.00")
    assert result["tax_total"] == Decimal("5.00")
    assert result["grand_total"] == Decimal("105.00")
    assert result["requires_manager_approval"] is False


def test_transaction_calculation_with_line_discount_approval():
    lines = valid_calculation_lines()
    lines[0]["line_discount_pct"] = "11"

    result = calculate_transaction_totals(lines)

    assert result["requires_manager_approval"] is True
    assert result["discount_total"] == Decimal("11.00")


def test_transaction_calculation_at_line_discount_limit():
    lines = valid_calculation_lines()
    lines[0]["line_discount_pct"] = "10"

    result = calculate_transaction_totals(lines)

    assert result["requires_manager_approval"] is False


def test_transaction_calculation_multiple_lines():
    lines = [
        {
            "line_no": 1,
            "sku_id": "SKU001",
            "qty": 1,
            "unit_price": "100.00",
            "line_discount_pct": "0",
            "tax_rate": 5
        },
        {
            "line_no": 2,
            "sku_id": "SKU002",
            "qty": 2,
            "unit_price": "200.00",
            "line_discount_pct": "0",
            "tax_rate": 12
        }
    ]

    result = calculate_transaction_totals(lines)

    assert result["subtotal"] == Decimal("500.00")
    assert result["discount_total"] == Decimal("0.00")
    assert result["tax_total"] == Decimal("53.00")
    assert result["grand_total"] == Decimal("553.00")
    assert len(result["lines"]) == 2


def test_transaction_calculation_returns_line_details():
    result = calculate_transaction_totals(
        valid_calculation_lines()
    )

    line = result["lines"][0]

    assert line["gross_amount"] == Decimal("100.00")
    assert line["discount_amount"] == Decimal("0.00")
    assert line["line_total"] == Decimal("100.00")
    assert line["tax_amount"] == Decimal("5.00")
    assert line["final_line_total"] == Decimal("105.00")


# ==================================================
# TENDER VALIDATION TESTS
# ==================================================

def test_tender_validation_success():
    tenders = [
        {
            "seq": 1,
            "method": "cash",
            "amount": "105.00"
        }
    ]

    result = validate_tenders(
        tenders,
        Decimal("105.00")
    )

    assert result is True


def test_tender_validation_multiple_payments():
    tenders = [
        {
            "seq": 1,
            "method": "cash",
            "amount": "50.00"
        },
        {
            "seq": 2,
            "method": "upi",
            "amount": "55.00"
        }
    ]

    assert validate_tenders(
        tenders,
        Decimal("105.00")
    ) is True


def test_tender_mismatch():
    tenders = [
        {
            "seq": 1,
            "method": "cash",
            "amount": "100.00"
        }
    ]

    with pytest.raises(TenderMismatchError):
        validate_tenders(
            tenders,
            Decimal("105.00")
        )


def test_tender_validation_rounds_tender_total():
    tenders = [
        {
            "seq": 1,
            "method": "cash",
            "amount": "50.005"
        },
        {
            "seq": 2,
            "method": "cash",
            "amount": "54.995"
        }
    ]

    assert validate_tenders(
        tenders,
        Decimal("105.00")
    ) is True


# ==================================================
# RECEIPT RETURN TESTS
# ==================================================

def test_receipt_return_success(app):
    with app.app_context():
        transaction = create_saved_transaction()

        result = create_receipt_return(
            transaction.txn_id,
            {
                "lines": [
                    {
                        "line_no": 1,
                        "qty": 1
                    }
                ],
                "refund_tender": {
                    "method": "cash"
                }
            }
        )

        assert result["return_id"]
        assert result["refund_amount"] == Decimal("100.00")

        updated_transaction = db.session.get(
            type(transaction),
            transaction.txn_id
        )

        assert updated_transaction.status == "returned"


def test_receipt_return_transaction_not_found(app):
    with app.app_context():
        with pytest.raises(
            LookupError,
            match="Transaction not found"
        ):
            create_receipt_return(
                str(uuid4()),
                {
                    "lines": [
                        {
                            "line_no": 1,
                            "qty": 1
                        }
                    ],
                    "refund_tender": {
                        "method": "cash"
                    }
                }
            )


def test_receipt_return_requires_lines(app):
    with app.app_context():
        with pytest.raises(
            TransactionValidationError,
            match="At least one return line is required"
        ):
            create_receipt_return(
                str(uuid4()),
                {
                    "lines": [],
                    "refund_tender": {
                        "method": "cash"
                    }
                }
            )


def test_receipt_return_requires_refund_tender(app):
    with app.app_context():
        with pytest.raises(
            TransactionValidationError,
            match="refund_tender must be an object"
        ):
            create_receipt_return(
                str(uuid4()),
                {
                    "lines": [
                        {
                            "line_no": 1,
                            "qty": 1
                        }
                    ],
                    "refund_tender": None
                }
            )


def test_receipt_return_rejects_invalid_refund_method(app):
    with app.app_context():
        with pytest.raises(
            TransactionValidationError,
            match="Invalid refund tender method"
        ):
            create_receipt_return(
                str(uuid4()),
                {
                    "lines": [
                        {
                            "line_no": 1,
                            "qty": 1
                        }
                    ],
                    "refund_tender": {
                        "method": "cheque"
                    }
                }
            )


def test_receipt_return_rejects_excess_quantity(app):
    with app.app_context():
        transaction = create_saved_transaction()

        with pytest.raises(
            ReturnValidationError,
            match="exceeds remaining quantity"
        ):
            create_receipt_return(
                transaction.txn_id,
                {
                    "lines": [
                        {
                            "line_no": 1,
                            "qty": 2
                        }
                    ],
                    "refund_tender": {
                        "method": "cash"
                    }
                }
            )


def test_receipt_return_rejects_duplicate_lines(app):
    with app.app_context():
        transaction = create_saved_transaction()

        with pytest.raises(
            TransactionValidationError,
            match="Duplicate return line number"
        ):
            create_receipt_return(
                transaction.txn_id,
                {
                    "lines": [
                        {
                            "line_no": 1,
                            "qty": 1
                        },
                        {
                            "line_no": 1,
                            "qty": 1
                        }
                    ],
                    "refund_tender": {
                        "method": "cash"
                    }
                }
            )


def test_receipt_return_rejects_missing_original_line(app):
    with app.app_context():
        transaction = create_saved_transaction()

        with pytest.raises(
            ReturnValidationError,
            match="Original transaction line 2 not found"
        ):
            create_receipt_return(
                transaction.txn_id,
                {
                    "lines": [
                        {
                            "line_no": 2,
                            "qty": 1
                        }
                    ],
                    "refund_tender": {
                        "method": "cash"
                    }
                }
            )


# ==================================================
# NO-RECEIPT RETURN TESTS
# ==================================================

def test_no_receipt_return_success(app):
    with app.app_context():
        result = create_no_receipt_return(
            valid_no_receipt_payload(),
            processed_by="CASHIER001"
        )

        assert result["return_id"]
        assert result["refund_amount"] == "500.00"
        assert result["mobile"] == "9876543210"
        assert result["processed_by"] == "CASHIER001"
        assert result["approved_by"] is None


def test_no_receipt_return_requires_employee_id(app):
    with app.app_context():
        with pytest.raises(
            TransactionValidationError,
            match="Authenticated employee ID is required"
        ):
            create_no_receipt_return(
                valid_no_receipt_payload(),
                processed_by=None
            )


@pytest.mark.parametrize(
    "mobile",
    [
        "1234567890",
        "987654321",
        "98765432101",
        "abcdefghij",
        "",
        None
    ]
)
def test_no_receipt_return_rejects_invalid_mobile(app, mobile):
    with app.app_context():
        with pytest.raises(
            TransactionValidationError,
            match="valid 10-digit Indian mobile number"
        ):
            create_no_receipt_return(
                valid_no_receipt_payload(mobile=mobile),
                processed_by="CASHIER001"
            )


def test_no_receipt_return_rejects_missing_lines(app):
    with app.app_context():
        payload = valid_no_receipt_payload()
        payload["lines"] = []

        with pytest.raises(
            TransactionValidationError,
            match="At least one return line is required"
        ):
            create_no_receipt_return(
                payload,
                processed_by="CASHIER001"
            )


def test_no_receipt_return_rejects_invalid_date(app):
    with app.app_context():
        payload = valid_no_receipt_payload()
        payload["business_date"] = "invalid-date"

        with pytest.raises(
            TransactionValidationError,
            match="Invalid business_date"
        ):
            create_no_receipt_return(
                payload,
                processed_by="CASHIER001"
            )


def test_no_receipt_return_requires_manager_approval(app):
    with app.app_context():
        with pytest.raises(
            NoReceiptReturnApprovalError,
            match="Manager approval required"
        ):
            create_no_receipt_return(
                valid_no_receipt_payload(
                    unit_price="1200.00"
                ),
                processed_by="CASHIER001"
            )


def test_no_receipt_return_daily_limit_exceeded(app):
    with app.app_context():
        with pytest.raises(
            NoReceiptReturnLimitError,
            match="Daily no-receipt return limit"
        ):
            create_no_receipt_return(
                valid_no_receipt_payload(
                    unit_price="2100.00"
                ),
                processed_by="CASHIER001"
            )


def test_no_receipt_return_with_manager_approval(app):
    with app.app_context():
        result = create_no_receipt_return(
            valid_no_receipt_payload(
                unit_price="1200.00"
            ),
            manager_approval={
                "manager_id": "MANAGER001"
            },
            processed_by="CASHIER001"
        )

        assert result["refund_amount"] == "1200.00"
        assert result["approved_by"] == "MANAGER001"


def test_no_receipt_return_rejects_invalid_manager_identity(app):
    with app.app_context():
        with pytest.raises(
            TransactionValidationError,
            match="Invalid manager approval identity"
        ):
            create_no_receipt_return(
                valid_no_receipt_payload(
                    unit_price="1200.00"
                ),
                manager_approval={
                    "manager_id": " "
                },
                processed_by="CASHIER001"
            )
