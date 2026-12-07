# demo_features.py - live walkthrough of F-01 to F-09 (run: python demo_features.py)
from datetime import date, datetime, timedelta
from pathlib import Path

from pos.data_files import load_skus
from pos.domain.discounts import check_discounts
from pos.domain.models import Transaction, TransactionLine, make_tender
from pos.domain.money import format_paise
from pos.domain.returns import create_return, create_return_no_receipt
from pos.domain.sales import create_sale
from pos.domain.tenders import validate_tenders
from pos.domain.voids import void_sale
from pos.reports.reconciliation import reconcile
from pos.sync.deduplication import deduplicate
from pos.sync.sync_queue import sync_queue
from pos.till.offline_queue import OfflineQueue
from pos.till.offline_sale import complete_offline_sale

SKUS = load_skus(Path(__file__).parent / "pos" / "data" / "sample" / "sample_sku.csv")


def section(title):
    input(f"\n=== {title} (press Enter) ===\n")


def sale_line(sku_id, qty, discount_pct=0):
    sku = SKUS[sku_id]
    return TransactionLine("a", 1, sku.sku_id, qty, sku.unit_price, discount_pct, sku.tax_rate)


def cash(amount, txn_id="a"):
    return make_tender(txn_id, 1, "cash", amount)


def make_sale(lines, tenders, **extra):
    return create_sale("a", "S001", "T01", "C01", "2026-12-03", lines, tenders, **extra)


def f01_create_a_sale():
    line = sale_line("SKU001", 2, 10)            # 2 x 1180.00, 10% off, 18% GST included
    txn = make_sale([line], [cash(212400)])["transaction"]
    print("subtotal    ", format_paise(txn.subtotal))
    print("discount    ", format_paise(txn.discount_total))
    print("grand total ", format_paise(txn.grand_total))
    print("tax inside  ", format_paise(txn.tax_total))
    print("status      ", txn.status)
    print("-- invalid input")
    print(make_sale([], [cash(100)])["error"])
    print(make_sale([sale_line("SKU001", 0)], [cash(0)])["error"])


def f02_discounts():
    line = sale_line("SKU001", 2, 12)            # 12% is above the 10% limit
    tender = [cash(207680)]
    refused = make_sale([line], tender)
    print(refused["error"])
    print(check_discounts("a", [line])["detail"])        # the exception message (R-01)
    approved = make_sale([line], tender, manager_id="M01", manager_pin="1234",
                         reason_code="price_match")
    print(approved["valid"], "|", approved["approval"])


def f03_returns_with_receipt():
    sold = Transaction("a", "S001", "T01", "C01", date(2026, 12, 2), status="completed")
    line = sale_line("SKU001", 2, 10)

    def ask(qty, day=date(2026, 12, 5)):
        return create_return(sold, [line], {}, [{"line_no": 1, "qty": qty}], day, "r1")

    print("return 1 of 2   ->", ask(1)["return_lines"][0])
    print("return 3 of 2   ->", ask(3)["error"])
    late = ask(1, date(2027, 1, 15))
    print("return too late ->", late["error"])
    print(late["detail"])


def f04_returns_without_receipt():
    item = TransactionLine("r1", 1, "SKU001", 1, 150000, 0, 18)        # 1,500.00
    print("no PIN         ->", create_return_no_receipt("9876543210", [item], 0, "r1")["error"])
    ok = create_return_no_receipt("9876543210", [item], 0, "r1", "M01", "1234")
    print("with manager   ->", ok["valid"], format_paise(ok["refund_amount"]), "|", ok["approval"])
    over = create_return_no_receipt("9876543210", [item], 100000, "r1", "M01", "1234")
    print("over day limit ->", over["error"])


def f05_tenders():
    print("T-02 short       ->", validate_tenders([make_tender("a", 1, "cash", 200000)], 212400))
    print("cash overpay     ->", validate_tenders([make_tender("a", 1, "cash", 250000)], 212400))
    print("-- each tender validates itself")
    for method, ref in [("card", "tok_123"), ("card", "4111111111111111"), ("cheque", None)]:
        print(f"{method:7} {str(ref):17} ->", make_tender("a", 1, method, 100, ref).validate())


def f06_offline_operation():
    queue = OfflineQueue(":memory:")
    start = datetime(2026, 12, 2, 9, 0)
    late = start + timedelta(hours=4, minutes=1)
    line = sale_line("SKU001", 2, 10)

    def sell(txn_id, tender, now):
        return complete_offline_sale(queue, txn_id, "S001", "T01", "C01", "2026-12-02",
                                     [line], [tender], now=now)

    result = sell("a", cash(212400, "a"), start)
    print("09:00 cash sale  ->", result["valid"], "| queue size", len(queue))
    result = sell("b", make_tender("b", 1, "card", 212400, "tok"), late)
    print("13:01 card sale  ->", result["error"], "| queue size", len(queue))
    result = sell("c", cash(212400, "c"), late)
    print("13:01 cash sale  ->", result["valid"], "| queue size", len(queue))


def f07_synchronisation():
    queue = OfflineQueue(":memory:")
    for i in range(1200):
        queue.add(str(i), {"txn_id": str(i)})
    sizes = []

    def fake_server(batch):
        sizes.append(len(batch))
        return {"accepted": [t["txn_id"] for t in batch], "duplicates": [], "rejected": []}

    print(sync_queue(queue, fake_server))
    print("batch sizes:", sizes)
    print("-- the same transaction sent twice")
    txn = {"txn_id": "a", "lines": [sale_line("SKU001", 2, 10)], "tenders": [], "grand_total": 212400}
    result = deduplicate([txn, txn], [])
    print("accepted:", len(result["accepted"]), "| duplicates:", result["duplicates"])


def f08_reconciliation():
    result = reconcile("T01", "2026-12-02", 1000000, 0, 995000, 0)     # 10,000.00 vs 9,950.00
    print("difference:", format_paise(result["difference"]))
    print("exceptions:", result["exceptions"])


def f09_void():
    sale = Transaction("a", "S001", "T01", "C01", date(2026, 12, 2), status="completed")
    ok = void_sale(sale, date(2026, 12, 2), "M01", "1234", "wrong_entry")
    print("same day, manager ->", ok["status"], "|", ok["approval"])
    print("next day          ->", void_sale(sale, date(2026, 12, 3), "M01", "1234", "wrong_entry")["error"])
    print("no manager        ->", void_sale(sale, date(2026, 12, 2))["error"])


if __name__ == "__main__":
    for title, demo in [
        ("F-01 Create a sale", f01_create_a_sale),
        ("F-02 Discounts", f02_discounts),
        ("F-03 Returns with receipt", f03_returns_with_receipt),
        ("F-04 Returns without receipt", f04_returns_without_receipt),
        ("F-05 Tenders", f05_tenders),
        ("F-06 Offline operation", f06_offline_operation),
        ("F-07 Synchronisation", f07_synchronisation),
        ("F-08 End-of-day reconciliation", f08_reconciliation),
        ("F-09 Void", f09_void),
    ]:
        section(title)
        demo()