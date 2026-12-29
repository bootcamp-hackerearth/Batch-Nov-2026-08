
from sqlalchemy import CheckConstraint, ForeignKey, Numeric

from pos.database.models import TxnLine


def test_txn_line_table_name():
    assert TxnLine.__tablename__ == "txn_line"


def test_txn_line_columns():
    expected_columns = [
        "txn_id",
        "line_no",
        "sku_id",
        "qty",
        "unit_price",
        "line_discount_pct",
        "tax_rate",
        "line_total",
    ]

    assert list(TxnLine.__table__.columns.keys()) == expected_columns


def test_txn_line_primary_key():
    assert list(TxnLine.__table__.primary_key.columns.keys()) == [
        "txn_id",
        "line_no",
    ]


def test_txn_line_foreign_key():
    foreign_keys = TxnLine.__table__.columns["txn_id"].foreign_keys

    assert len(foreign_keys) == 1
    assert list(foreign_keys)[0].target_fullname == "txn.txn_id"


def test_txn_line_money_columns():
    expected_types = {
        "unit_price": (10, 2),
        "line_discount_pct": (5, 2),
        "line_total": (12, 2),
    }

    for column_name, expected in expected_types.items():
        column_type = TxnLine.__table__.columns[column_name].type

        assert isinstance(column_type, Numeric)
        assert (column_type.precision, column_type.scale) == expected


def test_txn_line_check_constraints():
    constraints = [
        str(constraint.sqltext)
        for constraint in TxnLine.__table__.constraints
        if isinstance(constraint, CheckConstraint)
    ]

    assert len(constraints) == 3

    combined_sql = " ".join(constraints)

    assert "qty >= 1" in combined_sql
    assert "line_discount_pct BETWEEN 0 AND 100" in combined_sql
    assert "tax_rate IN (5, 12, 18, 28)" in combined_sql
    