
from sqlalchemy import CheckConstraint, Numeric

from pos.database.models import Tender


def test_tender_table_name():
    assert Tender.__tablename__ == "tender"


def test_tender_columns():
    expected_columns = [
        "txn_id",
        "seq",
        "method",
        "amount",
        "reference",
    ]

    assert list(Tender.__table__.columns.keys()) == expected_columns


def test_tender_primary_key():
    assert list(Tender.__table__.primary_key.columns.keys()) == [
        "txn_id",
        "seq",
    ]


def test_tender_foreign_key():
    foreign_keys = Tender.__table__.columns["txn_id"].foreign_keys

    assert len(foreign_keys) == 1
    assert list(foreign_keys)[0].target_fullname == "txn.txn_id"


def test_tender_amount_precision():
    amount_type = Tender.__table__.columns["amount"].type

    assert isinstance(amount_type, Numeric)
    assert amount_type.precision == 12
    assert amount_type.scale == 2


def test_tender_reference_is_nullable():
    assert Tender.__table__.columns["reference"].nullable is True


def test_tender_method_check_constraint():
    constraints = [
        constraint
        for constraint in Tender.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    ]

    assert len(constraints) == 1

    constraint_sql = str(constraints[0].sqltext)

    for method in ["cash", "card", "upi", "gift_card"]:
        assert method in constraint_sql
