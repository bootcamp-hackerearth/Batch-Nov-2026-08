import pytest
from datetime import date

from pos.domain.models import Transaction
from pos.domain.voids import void_transaction


@pytest.fixture
def transaction():
    return Transaction(
        txn_id="T001",
        store_id="S001",
        till_id="TILL01",
        cashier_id="C001",
        business_date=date(2026, 12, 3),
        status="completed",
        subtotal=10000,
        discount_total=0,
        tax_total=0,
        grand_total=10000,
        offline=False
    )


def test_successful_void(transaction):
    result = void_transaction(
        transaction,
        date(2026, 12, 3),
        "M001",
        "damaged"
    )

    assert result["status"] == "voided"
    assert result["transaction"].status == "voided"
    assert result["approval"].id == "VOID-T001"
    assert result["approval"].txn_id == "T001"
    assert result["approval"].action == "void"
    assert result["approval"].manager_id == "M001"
    assert result["approval"].reason_code == "damaged"


def test_void_only_completed_transaction(transaction):
    transaction.status = "pending"

    with pytest.raises(ValueError, match="Only completed transactions can be voided"):
        void_transaction(transaction, date(2026, 12, 3), "M001", "damaged")


def test_void_wrong_business_date(transaction):
    with pytest.raises(ValueError, match="same business day"):
        void_transaction(transaction, date(2026, 12, 4), "M001", "damaged")


def test_void_missing_manager_id(transaction):
    with pytest.raises(ValueError, match="Manager ID is required"):
        void_transaction(transaction, date(2026, 12, 3), "", "damaged")


def test_void_manager_id_only_spaces(transaction):
    with pytest.raises(ValueError, match="Manager ID is required"):
        void_transaction(transaction, date(2026, 12, 3), "   ", "damaged")


def test_void_invalid_reason(transaction):
    with pytest.raises(ValueError, match="Invalid void reason"):
        void_transaction(transaction, date(2026, 12, 3), "M001", "invalid_reason")


@pytest.mark.parametrize(
    "reason",
    ["price_match", "damaged", "loyalty_goodwill", "other"]
)
def test_void_all_valid_reasons(transaction, reason):
    result = void_transaction(
        transaction,
        date(2026, 12, 3),
        "M001",
        reason
    )

    assert result["status"] == "voided"
    assert result["approval"].reason_code == reason