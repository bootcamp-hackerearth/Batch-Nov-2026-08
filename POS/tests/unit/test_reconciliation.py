
import pytest
from datetime import date, datetime



from pos.reports.reconciliation import reconcile_till

@pytest.fixture
def sample_data():

    transactions = [
        {
            "txn_id": "T001",
            "till_id": "Till01",
            "business_date": date(2026, 12, 3),
            "status": "completed",
            "grand_total": 1000,
            "change": 0
        },
        {
            "txn_id": "T002",
            "till_id": "Till01",
            "business_date": date(2026, 12, 3),
            "status": "completed",
            "grand_total": 500,
            "change": 50
        },
        {
            "txn_id": "T003",
            "till_id": "Till02",
            "business_date": date(2026, 12, 3),
            "status": "completed",
            "grand_total": 2000,
            "change": 0
        },
        {
            "txn_id": "T004",
            "till_id": "Till01",
            "business_date": date(2026, 12, 3),
            "status": "pending",
            "grand_total": 300,
            "change": 0
        }
    ]

    refunds = [
        {
            "original_txn_id": "T001",
            "refund_amount": 200,
            "created_at": datetime(2026, 12, 3, 12, 0)
        }
    ]

    tenders = [
        {"txn_id": "T001", "amount": 1000},
        {"txn_id": "T002", "amount": 500},
        {"txn_id": "T003", "amount": 2000}
    ]

    return transactions, refunds, tenders


def test_successful_reconciliation(sample_data):

    transactions, refunds, tenders = sample_data

    result = reconcile_till(
        transactions,
        refunds,
        tenders,
        "Till01",
        date(2026, 12, 3)
    )

    assert result["total_sales"] == 1500
    assert result["total_refunds"] == 200
    assert result["expected_sales"] == 1300
    assert result["total_tenders"] == 1500
    assert result["total_change"] == 50
    assert result["actual_collections"] == 1450
    assert result["difference"] == -150
    assert result["status"] == "EXCEPTION"


def test_reconciliation_passed():

    business_date = date(2026, 12, 3)

    transactions = [
        {
            "txn_id": "T001",
            "till_id": "Till01",
            "business_date": business_date,
            "status": "completed",
            "grand_total": 1000,
            "change": 0
        }
    ]

    refunds = []

    tenders = [
        {"txn_id": "T001", "amount": 1000}
    ]

    result = reconcile_till(
        transactions, refunds, tenders,
        "Till01", business_date
    )

    assert result["difference"] == 0
    assert result["status"] == "PASSED"


def test_no_transactions():

    result = reconcile_till(
        [], [], [],
        "Till01",
        date(2026, 12, 3)
    )

    assert result["total_sales"] == 0
    assert result["total_refunds"] == 0
    assert result["expected_sales"] == 0
    assert result["total_tenders"] == 0
    assert result["actual_collections"] == 0
    assert result["difference"] == 0
    assert result["status"] == "PASSED"


def test_ignores_other_till_transactions(sample_data):

    transactions, refunds, tenders = sample_data

    result = reconcile_till(
        transactions, refunds, tenders,
        "Till01",
        date(2026, 12, 3)
    )

    assert result["total_sales"] == 1500
    assert result["total_tenders"] == 1500


def test_ignores_refunds_from_other_dates():

    business_date = date(2026, 12, 3)

    transactions = [
        {
            "txn_id": "T001",
            "till_id": "Till01",
            "business_date": business_date,
            "status": "completed",
            "grand_total": 1000,
            "change": 0
        }
    ]

    refunds = [
        {
            "original_txn_id": "T001",
            "refund_amount": 200,
            "created_at": datetime(2026, 12, 2, 12, 0)
        }
    ]

    tenders = [
        {"txn_id": "T001", "amount": 1000}
    ]

    result = reconcile_till(
        transactions, refunds, tenders,
        "Till01", business_date
    )

    assert result["total_refunds"] == 0
    assert result["expected_sales"] == 1000
    assert result["status"] == "PASSED"


def test_missing_change_defaults_to_zero():

    business_date = date(2026, 12, 3)

    transactions = [
        {
            "txn_id": "T001",
            "till_id": "Till01",
            "business_date": business_date,
            "status": "completed",
            "grand_total": 500
        }
    ]

    tenders = [
        {"txn_id": "T001", "amount": 500}
    ]

    result = reconcile_till(
        transactions, [], tenders,
        "Till01", business_date
    )

    assert result["total_change"] == 0
    assert result["difference"] == 0
    assert result["status"] == "PASSED"
