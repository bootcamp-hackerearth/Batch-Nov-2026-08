from pos.central.models import Base, Txn, TxnLine, Tender


def test_all_tables_registered():
    assert set(Base.metadata.tables.keys()) == {
        "txn",
        "txn_line",
        "tender",
        "approval_log",
        "return_line",
        "no_receipt_return",
    }


def test_txn_primary_key():
    assert [column.name for column in Txn.__table__.primary_key.columns] == [
        "txn_id"
    ]


def test_txn_line_composite_primary_key():
    assert [column.name for column in TxnLine.__table__.primary_key.columns] == [
        "txn_id",
        "line_no",
    ]


def test_tender_composite_primary_key():
    assert [column.name for column in Tender.__table__.primary_key.columns] == [
        "txn_id",
        "seq",
    ]


def test_foreign_keys():
    assert "txn.txn_id" in {
        fk.target_fullname
        for fk in TxnLine.__table__.foreign_keys
    }

    assert "txn.txn_id" in {
        fk.target_fullname
        for fk in Tender.__table__.foreign_keys
    }


def test_check_constraints():
    for model in (Txn, TxnLine, Tender):
        assert len(model.__table__.constraints) >= 2