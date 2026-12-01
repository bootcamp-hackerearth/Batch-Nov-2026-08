
from datetime import date
from decimal import Decimal

from pos.domain.models import Transaction, TransactionLine, Tender
from pos.sync.offline_handler import process_completed_transaction
from pos.sync.offline_queue import get_pending_transactions


def create_sample_data():
    transaction = Transaction(
        txn_id="TXN100",
        store_id="STORE01",
        till_id="TILL01",
        cashier_id="CASHIER01",
        business_date=date.today(),
        status="completed",
        subtotal=10000,
        discount_total=0,
        tax_total=0,
        grand_total=10000,
        offline=True,
    )

    lines = [
        TransactionLine(
            txn_id="TXN100",
            line_no=1,
            sku_id="SKU100",
            qty=2,
            unit_price=5000,
            line_discount_pct=Decimal("0"),
            tax_rate=Decimal("0"),
            line_total=10000,
        )
    ]

    tenders = [
        Tender("TXN100", 1, "cash", 10000)
    ]

    return transaction, lines, tenders


def test_store_transaction_when_central_service_unavailable(tmp_path):
    db_path = tmp_path / "offline.db"
    transaction, lines, tenders = create_sample_data()

    def send_to_central(*args):
        raise AssertionError("Central service should not be called.")

    result = process_completed_transaction(
        transaction,
        lines,
        tenders,
        central_service_available=False,
        send_to_central=send_to_central,
        db_path=db_path,
    )

    pending = get_pending_transactions(db_path)

    assert result == "stored_offline"
    assert len(pending) == 1
    assert pending[0]["txn_id"] == "TXN100"


def test_send_transaction_when_central_service_available():
    transaction, lines, tenders = create_sample_data()
    sent_transactions = []

    def send_to_central(transaction, lines, tenders):
        sent_transactions.append(transaction.txn_id)

    result = process_completed_transaction(
        transaction,
        lines,
        tenders,
        central_service_available=True,
        send_to_central=send_to_central,
    )

    assert result == "sent_to_central"
    assert sent_transactions == ["TXN100"]
