"""Reading the sample SKU file (F-01 sample data). Files are opened with `with`."""
from __future__ import annotations

import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import NamedTuple

from pos.exceptions import DataFileError

VALID_TAX_RATES = (5, 12, 18, 28)


class Sku(NamedTuple):
    sku_id: str
    name: str
    unit_price: int   # paise
    tax_rate: int


def _parse_row(row: dict[str, str], row_number: int) -> Sku:
    try:
        price = int(Decimal(row["unit_price"]) * 100)
        tax_rate = int(row["tax_rate"])
        sku = Sku(row["sku_id"], row["name"], price, tax_rate)
    except (KeyError, ValueError, InvalidOperation) as error:
        raise DataFileError(f"row {row_number}: bad or missing value ({error})") from error
    if price <= 0:
        raise DataFileError(f"row {row_number}: price must be above zero")
    if tax_rate not in VALID_TAX_RATES:
        raise DataFileError(f"row {row_number}: tax rate {tax_rate} is not one of {VALID_TAX_RATES}")
    return sku


def load_skus(path: str | Path) -> dict[str, Sku]:
    """Read the SKU csv into a dict of sku_id -> Sku (prices in paise)."""
    skus: dict[str, Sku] = {}
    try:
        with open(path, newline="", encoding="utf-8") as csv_file:
            for row_number, row in enumerate(csv.DictReader(csv_file), start=2):
                sku = _parse_row(row, row_number)
                skus[sku.sku_id] = sku
    except FileNotFoundError as error:
        raise DataFileError(f"SKU file not found: {path}") from error
    return skus