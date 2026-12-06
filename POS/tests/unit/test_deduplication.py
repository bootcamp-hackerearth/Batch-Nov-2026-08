
import pytest

from pos.sync.deduplication import deduplicate
from pos.domain.models import TransactionLine


@pytest.fixture
def sample_batch():

    batch = [
        {
            "txn_id": "T001",
            "lines": [
                TransactionLine(
                    txn_id="T001",
                    line_no=1,
                    sku_id="SKU001",
                    qty=2,
                    unit_price=10000,
                    line_discount_pct=0,
                    tax_rate=0,
                    line_total=20000
                )
            ],
            "grand_total": 20000
        },
        {
            "txn_id": "T002",
            "lines": [
                TransactionLine(
                    txn_id="T002",
                    line_no=1,
                    sku_id="SKU002",
                    qty=1,
                    unit_price=50000,
                    line_discount_pct=0,
                    tax_rate=0,
                    line_total=50000
                )
            ],
            "grand_total": 50000
        }
    ]

    return batch


def test_accept_valid_transactions(sample_batch):

    result = deduplicate(sample_batch, [])

    assert len(result["accepted"]) == 2
    assert result["duplicates"] == []
    assert result["rejected"] == []


def test_detect_existing_duplicate(sample_batch):

    result = deduplicate(sample_batch, ["T001"])

    assert len(result["accepted"]) == 1
    assert result["duplicates"] == ["T001"]
    assert result["accepted"][0]["txn_id"] == "T002"


def test_detect_duplicate_in_same_batch():

    line = TransactionLine(
        txn_id="T001",
        line_no=1,
        sku_id="SKU001",
        qty=1,
        unit_price=10000,
        line_discount_pct=0,
        tax_rate=0,
        line_total=10000
    )

    batch = [
        {
            "txn_id": "T001",
            "lines": [line],
            "grand_total": 10000
        },
        {
            "txn_id": "T001",
            "lines": [line],
            "grand_total": 10000
        }
    ]

    result = deduplicate(batch, [])

    assert len(result["accepted"]) == 1
    assert result["duplicates"] == ["T001"]


def test_reject_incorrect_totals(sample_batch):

    batch = [sample_batch[0].copy()]
    batch[0]["grand_total"] = 50000

    result = deduplicate(batch, [])

    assert result["accepted"] == []
    assert result["rejected"][0]["txn_id"] == "T001"
    assert result["rejected"][0]["reason"] == "totals do not match"


def test_reject_missing_lines():

    batch = [
        {
            "txn_id": "T001",
            "grand_total": 10000
        }
    ]

    result = deduplicate(batch, [])

    assert result["accepted"] == []
    assert result["rejected"][0]["txn_id"] == "T001"
    assert "lines" in result["rejected"][0]["reason"]


def test_reject_invalid_line_data():

    batch = [
        {
            "txn_id": "T001",
            "lines": None,
            "grand_total": 10000
        }
    ]

    result = deduplicate(batch, [])

    assert result["accepted"] == []
    assert len(result["rejected"]) == 1


def test_empty_batch():

    result = deduplicate([], [])

    assert result == {
        "accepted": [],
        "duplicates": [],
        "rejected": []
    }


def test_multiple_existing_duplicates(sample_batch):

    result = deduplicate(sample_batch, ["T001", "T002"])

    assert result["accepted"] == []
    assert result["duplicates"] == ["T001", "T002"]
    assert result["rejected"] == []
