
from decimal import Decimal

from pos.central.services.transaction_service import (
    calculate_transaction_totals,
    validate_tenders,
    validate_transaction_payload,
    TenderMismatchError,
)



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

    print("T-01 calculation passed!")



def test_tender_validation():

    tenders = [
        {
            "seq": 1,
            "method": "cash",
            "amount": 2124,
        }
    ]

    result = validate_tenders(
        tenders,
        Decimal("2124.00")
    )

    assert result is True

    print("Tender validation passed!")


def test_tender_mismatch():

    tenders = [
        {
            "seq": 1,
            "method": "cash",
            "amount": 2000,
        }
    ]

    try:
        validate_tenders(
            tenders,
            Decimal("2124.00")
        )
        assert False, "Expected TenderMismatchError"

    except TenderMismatchError:
        print("Tender mismatch test passed!")


def test_request_validation():

    data = {
        "store_id": "STORE001",
        "till_id": "TILL001",
        "cashier_id": "CASHIER001",
        "business_date": "2026-12-12",
        "offline": False,
        "lines": [
            {
                "line_no": 1,
                "sku_id": "SKU001",
                "qty": 2,
                "unit_price": 1180,
                "line_discount_pct": 10,
                "tax_rate": 18,
            }
        ],
        "tenders": [
            {
                "seq": 1,
                "method": "cash",
                "amount": 2124,
            }
        ],
    }

    assert validate_transaction_payload(data) is True

    print("Request validation passed!")
