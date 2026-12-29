
from sqlalchemy import CheckConstraint, Numeric

from pos.database.models import Txn


def test_txn_table_name():
    assert Txn.__tablename__ == "txn"


def test_txn_columns():
    expected_columns = [
        "txn_id",
        "store_id",
        "till_id",
        "cashier_id",
        "business_date",
        "status",
        "subtotal",
        "discount_total",
        "tax_total",
        "grand_total",
        "offline",
        "synced_at",
    ]

    assert list(Txn.__table__.columns.keys()) == expected_columns


def test_txn_primary_key():
    assert Txn.__table__.primary_key.columns.keys() == ["txn_id"]


def test_synced_at_is_nullable():
    assert Txn.__table__.columns["synced_at"].nullable is True


def test_money_columns_use_numeric_12_2():
    money_columns = [
        "subtotal",
        "discount_total",
        "tax_total",
        "grand_total",
    ]

    for column_name in money_columns:
        column_type = Txn.__table__.columns[column_name].type
        assert isinstance(column_type, Numeric)
        assert column_type.precision == 12
        assert column_type.scale == 2


def test_status_check_constraint():
    constraints = [
        constraint
        for constraint in Txn.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    ]

    assert len(constraints) == 1

    constraint_sql = str(constraints[0].sqltext)

    for status in [
        "open",
        "completed",
        "voided",
        "partially_returned",
        "returned",
    ]:
        assert status in constraint_sql
