
from datetime import date

from pos.domain.models import TransactionLine
from pos.domain.returns import (
    create_return,
    create_no_receipt_return
)


# F-03: Test receipt-based return

def test_create_return():

    original_txn = {
        "txn_id": "TXN001",
        "business_date": date(2026, 11, 20),
        "lines": [
            TransactionLine(
                txn_id="TXN001",
                line_no=1,
                sku_id="SKU001",
                qty=2,
                unit_price=10000,
                line_discount_pct=0,
                tax_rate=18,
                line_total=20000
            )
        ]
    }

    return_lines = [
        {"line_no": 1, "qty": 1}
    ]

    result = create_return(
        original_txn,
        return_lines,
        [],
        date(2026, 11, 25)
    )

    assert result["original_txn_id"] == "TXN001"
    assert result["status"] == "return_created"
    assert result["lines"][0]["qty_returned"] == 1


# F-03: Test return quantity exceeding sold quantity

def test_return_quantity_exceeded():

    original_txn = {
        "txn_id": "TXN001",
        "business_date": date(2026, 11, 20),
        "lines": [
            TransactionLine(
                "TXN001", 1, "SKU001", 2, 10000, 0, 18, 20000
            )
        ]
    }

    try:
        create_return(
            original_txn,
            [{"line_no": 1, "qty": 3}],
            [],
            date(2026, 11, 25)
        )
        assert False, "Expected ValueError"

    except ValueError:
        assert True


# F-04: Test no-receipt return

def test_no_receipt_return():

    result = create_no_receipt_return(
        mobile="9876543210",
        return_amount=50000,
        return_date=date(2026, 12, 1),
        daily_returns=[]
    )

    assert result["mobile"] == "9876543210"
    assert result["refund_amount"] == 50000
    assert result["status"] == "return_created"


# F-04: Test manager approval required

def test_manager_approval_required():

    try:
        create_no_receipt_return(
            mobile="9876543210",
            return_amount=150000,
            return_date=date(2026, 12, 1),
            daily_returns=[]
        )
        assert False, "Expected ValueError"

    except ValueError as error:
        assert str(error) == "Manager approval required"
