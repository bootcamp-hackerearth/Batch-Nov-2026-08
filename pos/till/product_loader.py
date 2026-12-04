import csv
from pathlib import Path
from decimal import Decimal


PRODUCT_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "sample"
    / "sample_sku.csv"
)


def load_products():
    """Load products from CSV with prices in paise."""

    products = {}

    with open(PRODUCT_FILE, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            sku_id = row["sku_id"]

            products[sku_id] = {
                "sku_id": sku_id,
                "product_name": row["product_name"],
                "price": int(round(float(row["price"]) * 100)),
                "stock_quantity": int(row["stock_quantity"]),
                "tax_rate": Decimal(row["tax_rate"]),
            }

    return products