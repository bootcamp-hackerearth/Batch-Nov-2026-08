import pytest
from pos.till.cli import collect_sale_lines, parse_quantity
def test_collect_sale_lines_valid_product(monkeypatch):
    inputs = iter(["SKU001", "2", "done"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    lines = collect_sale_lines("TXN001")

    assert len(lines) == 1
    assert lines[0].txn_id == "TXN001"
    assert lines[0].sku_id == "SKU001"
    assert lines[0].qty == 2
    assert lines[0].unit_price == 6000


def test_collect_sale_lines_invalid_sku_then_valid(monkeypatch):
    inputs = iter(["INVALID", "SKU002", "1", "done"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    lines = collect_sale_lines("TXN002")

    assert len(lines) == 1
    assert lines[0].sku_id == "SKU002"


def test_collect_sale_lines_insufficient_stock(monkeypatch):
    inputs = iter(["SKU001", "200", "done"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    lines = collect_sale_lines("TXN003")

    assert lines == []


@pytest.mark.parametrize(
    "sku_id, quantity, expected_price",
    [
        ("SKU001", "1", 6000),
        ("SKU002", "2", 4500),
        ("SKU003", "3", 3000),
    ],
)
def test_collect_sale_lines_parametrized(
    monkeypatch, sku_id, quantity, expected_price
):
    inputs = iter([sku_id, quantity, "done"])
    monkeypatch.setattr("builtins.input", lambda _: next(inputs))

    lines = collect_sale_lines("TXN004")

    assert len(lines) == 1
    assert lines[0].sku_id == sku_id
    assert lines[0].qty == int(quantity)
    assert lines[0].unit_price == expected_price


# pytest.raises tests for quantity validation

def test_parse_quantity_invalid_text():
    with pytest.raises(ValueError):
        parse_quantity("abc")


def test_parse_quantity_zero():
    with pytest.raises(ValueError):
        parse_quantity("0")


def test_parse_quantity_negative():
    with pytest.raises(ValueError):
        parse_quantity("-5")


def test_parse_quantity_valid():
    assert parse_quantity("2") == 2
