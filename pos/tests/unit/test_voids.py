from datetime import date
import pytest

from pos.domain.models import Transaction
from pos.domain.voids import void_transaction


def create_transaction(status="completed"):
    return Transaction(
        txn_id="TXN001",
        store_id="S001",
        till_id="T01",
        cashier_id="C001",
        business_date=date(2026, 12, 2),
        status=status,
        subtotal=10000,
        discount_total=0,
        tax_total=0,
        grand_total=10000,
        offline=False,
    )


def valid_manager(manager_id, manager_pin):
    return manager_id == "M001" and manager_pin == "1234"


def test_successful_same_day_void():
    transaction = create_transaction()

    approval = void_transaction(
        transaction=transaction,
        current_business_date=date(2026, 12, 2),
        manager_id="M001",
        manager_pin="1234",
        approval_log_id=1,
        reason_code="damaged",
        verify_manager=valid_manager,
    )

    assert transaction.status == "voided"
    assert approval.txn_id == "TXN001"
    assert approval.action == "void"
    assert approval.manager_id == "M001"
    assert approval.reason_code == "damaged"


def test_void_rejected_after_business_day():
    transaction = create_transaction()

    with pytest.raises(ValueError, match="same business day"):
        void_transaction(
            transaction, date(2026, 12, 3),
            "M001", "1234", 1, "damaged", valid_manager
        )


def test_void_rejected_for_non_completed_transaction():
    transaction = create_transaction(status="pending")

    with pytest.raises(ValueError, match="Only completed"):
        void_transaction(
            transaction, date(2026, 12, 2),
            "M001", "1234", 1, "damaged", valid_manager
        )


def test_void_rejected_for_invalid_manager():
    transaction = create_transaction()

    with pytest.raises(ValueError, match="Invalid manager"):
        void_transaction(
            transaction, date(2026, 12, 2),
            "M001", "wrong", 1, "damaged", valid_manager
        )


def test_void_rejected_without_manager_id():
    transaction = create_transaction()

    with pytest.raises(ValueError, match="Manager ID"):
        void_transaction(
            transaction, date(2026, 12, 2),
            "", "1234", 1, "damaged", valid_manager
        )


def test_void_rejected_without_reason():
    transaction = create_transaction()

    with pytest.raises(ValueError, match="Void reason"):
        void_transaction(
            transaction, date(2026, 12, 2),
            "M001", "1234", 1, "", valid_manager
        )


def test_transaction_cannot_be_voided_twice():
    transaction = create_transaction()

    void_transaction(
        transaction, date(2026, 12, 2),
        "M001", "1234", 1, "damaged", valid_manager
    )

    with pytest.raises(ValueError, match="Only completed"):
        void_transaction(
            transaction, date(2026, 12, 2),
            "M001", "1234", 2, "damaged", valid_manager
        )