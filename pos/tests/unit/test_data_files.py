from pathlib import Path

import pytest

from pos.data_files import Sku, load_skus
from pos.exceptions import DataFileError

SAMPLE = Path(__file__).resolve().parents[2] / "data" / "sample" / "sample_sku.csv"


def write_csv(tmp_path, text):
    path = tmp_path / "skus.csv"
    path.write_text(text, encoding="utf-8")
    return path


def test_load_skus_reads_prices_as_paise(tmp_path):
    path = write_csv(tmp_path, "sku_id,name,unit_price,tax_rate\nSKU001,Desk Lamp,1180.00,18\n")
    assert load_skus(path) == {"SKU001": Sku("SKU001", "Desk Lamp", 118000, 18)}


def test_sample_file_has_20_valid_skus():
    skus = load_skus(SAMPLE)
    assert len(skus) == 20
    assert {s.tax_rate for s in skus.values()} == {5, 12, 18, 28}
    assert all(9900 <= s.unit_price <= 499900 for s in skus.values())
    assert skus["SKU001"].unit_price == 118000          # the T-01 SKU
    assert skus["SKU001"].tax_rate == 18


def test_missing_file_raises_data_file_error(tmp_path):
    with pytest.raises(DataFileError, match="SKU file not found"):
        load_skus(tmp_path / "nope.csv")


@pytest.mark.parametrize("row, message", [
    ("SKU001,Lamp,1180.00,7", "row 2: tax rate 7"),
    ("SKU001,Lamp,abc,18", "row 2: bad or missing value"),
    ("SKU001,Lamp,0.00,18", "row 2: price must be above zero"),
    ("SKU001,Lamp,1180.00,x", "row 2: bad or missing value"),
])
def test_bad_rows_raise_with_the_row_number(tmp_path, row, message):
    path = write_csv(tmp_path, f"sku_id,name,unit_price,tax_rate\n{row}\n")
    with pytest.raises(DataFileError, match=message):
        load_skus(path)


def test_missing_column_raises(tmp_path):
    path = write_csv(tmp_path, "sku_id,name,tax_rate\nSKU001,Lamp,18\n")
    with pytest.raises(DataFileError, match="row 2"):
        load_skus(path)