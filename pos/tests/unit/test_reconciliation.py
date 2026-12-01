
from datetime import date, datetime
from decimal import Decimal

from pos.domain.models import (
    Transaction,
    Tender,
    ReturnLine,
    NoReceiptReturn,
)
from pos.reports.reconciliation import reconcile_end_of_day


def create_transaction():
    return Transaction(
        txn_id="TXN001",
        store_id="STORE001",
        till_id="TILL001",
        cashier_id="CASHIER001",
        business_date=date(2026, 12, 1),
        status="completed",
        subtotal=10000,
        discount_total=0,
        tax_total=0,
        grand_total=10000,
        offline=False,
        change_given=1000,
    )


def test_balanced_transaction():
    transaction = create_transaction()

    tenders = [
        Tender("TXN001", 1, "cash", 11000)
    ]

    result = reconcile_end_of_day(
        [transaction], tenders, [], []
    )

    assert result[0]["net_sales"] == 10000
    assert result[0]["net_tenders"] == 10000
    assert result[0]["balanced"] is True


def test_receipt_based_refund():
    transaction = create_transaction()

    receipt_returns = [
        ReturnLine(
            return_id="RET001",
            original_txn_id="TXN001",
            line_no=1,
            qty_returned=1,
            refund_amount=2000,
            created_at=datetime.now(),
        )
    ]

    tenders = [
        Tender("TXN001", 1, "cash", 10000)
    ]

    result = reconcile_end_of_day(
        [transaction], tenders, receipt_returns, []
    )

    assert result[0]["refund_total"] == 2000
    assert result[0]["net_sales"] == 8000
    assert result[0]["balanced"] is False


def test_no_receipt_refund():
    transaction = create_transaction()

    no_receipt_returns = [
        NoReceiptReturn(
            return_id="RET002",
            customer_mobile="9876543210",
            sku_id="SKU001",
            qty_returned=1,
            refund_amount=1000,
            created_at=datetime.now(),
            till_id="TILL001",
            business_date=date(2026, 12, 1),
        )
    ]

    result = reconcile_end_of_day(
        [transaction], [], [], no_receipt_returns
    )

    assert result[0]["refund_total"] == 1000
    assert result[0]["net_sales"] == 9000


def test_unassigned_no_receipt_refund():
    no_receipt_returns = [
        NoReceiptReturn(
            return_id="RET003",
            customer_mobile="9876543210",
            sku_id="SKU002",
            qty_returned=1,
            refund_amount=500,
            created_at=datetime.now(),
        )
    ]

    try:
        reconcile_end_of_day([], [], [], no_receipt_returns)
        assert False, "Expected ValueError"
    except ValueError:
        assert True
