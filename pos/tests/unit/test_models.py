from datetime import date, datetime
from decimal import Decimal

from pos.domain.models import (
    Transaction,
    TransactionLine,
    Tender,
    ApprovalLog,
    ReturnLine,
)


def test_transaction_model():
    transaction = Transaction(
        txn_id="TXN001",
        store_id="STORE01",
        till_id="TILL01",
        cashier_id="CASHIER01",
        business_date=date(2026, 12, 1),
        status="completed",
        subtotal=20000,
        discount_total=2000,
        tax_total=2746,
        grand_total=18000,
        offline=False,
    )

    assert transaction.txn_id == "TXN001"
    assert transaction.grand_total == 18000


def test_transaction_line_model():
    line = TransactionLine(
        txn_id="TXN001",
        line_no=1,
        sku_id="SKU001",
        qty=2,
        unit_price=10000,
        line_discount_pct=Decimal("10"),
        tax_rate=Decimal("18"),
        line_total=18000,
    )

    assert line.qty == 2
    assert line.line_total == 18000


def test_tender_model():
    tender = Tender(
        txn_id="TXN001",
        seq=1,
        method="cash",
        amount=18000,
        reference=None,
    )

    assert tender.method == "cash"
    assert tender.amount == 18000


def test_approval_log_model():
    approval = ApprovalLog(
        id=1,
        txn_id="TXN001",
        action="discount_approval",
        manager_id="MGR001",
        reason_code="HIGH_DISCOUNT",
        created_at=datetime(2026, 12, 1, 10, 30),
    )

    assert approval.manager_id == "MGR001"
    assert approval.reason_code == "HIGH_DISCOUNT"


def test_return_line_model():
    return_line = ReturnLine(
        return_id="RET001",
        original_txn_id="TXN001",
        line_no=1,
        qty_returned=1,
        refund_amount=9000,
        created_at=datetime(2026, 12, 1, 11, 0),
    )

    assert return_line.return_id == "RET001"
    assert return_line.qty_returned == 1
    assert return_line.refund_amount == 9000