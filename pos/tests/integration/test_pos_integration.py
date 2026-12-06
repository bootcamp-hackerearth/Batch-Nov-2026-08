from datetime import date
from decimal import Decimal

from pos.domain.models import Transaction, TransactionLine, Tender
from pos.domain.totals import calculate_transaction_totals
from pos.domain.tenders import validate_tenders
from pos.sync.offline_queue import (
    store_completed_transaction,
    get_completed_transaction,
)


def test_complete_sale_integration(tmp_path):
    """
    Integration test:
    Calculate sale total, validate payment,
    store transaction in SQLite, and retrieve it.
    """

    # 1. Create transaction line
    txn_id = "TEST-TXN-001"

    line = TransactionLine(
        txn_id=txn_id,
        line_no=1,
        sku_id="SKU001",
        qty=2,
        unit_price=6000,
        line_discount_pct=Decimal("10"),
        tax_rate=Decimal("0"),
        line_total=10800,
    )

    # 2. Calculate transaction totals
    totals = calculate_transaction_totals([line])

    assert totals["grand_total"] == 10800

    # 3. Create and validate tender
    tender = Tender(
        txn_id=txn_id,
        seq=1,
        method="cash",
        amount=10800,
    )

    payment_result = validate_tenders(
        grand_total=totals["grand_total"],
        tenders=[tender],
    )

    assert payment_result["valid"] is True

    # 4. Create transaction
    transaction = Transaction(
        txn_id=txn_id,
        store_id="STORE001",
        till_id="TILL001",
        cashier_id="CASHIER001",
        business_date=date.today(),
        status="completed",
        subtotal=12000,
        discount_total=1200,
        tax_total=0,
        grand_total=10800,
        offline=False,
    )

    # 5. Store transaction in SQLite
    db_path = tmp_path / "test_pos.db"

    store_completed_transaction(
        transaction,
        [line],
        [tender],
        db_path=db_path,
    )

    # 6. Retrieve transaction from SQLite
    saved_transaction = get_completed_transaction(
        txn_id,
        db_path=db_path,
    )

    # 7. Verify stored transaction
    assert saved_transaction is not None
    assert saved_transaction["transaction"].txn_id == txn_id
    assert saved_transaction["transaction"].grand_total == 10800
    assert saved_transaction["lines"][0].sku_id == "SKU001"
    assert saved_transaction["tenders"][0].amount == 10800
