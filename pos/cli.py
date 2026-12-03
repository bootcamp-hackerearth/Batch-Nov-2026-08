import argparse
from datetime import date
from typing import List, Optional

from pos.config import Config
from pos.domain.exceptions import PosError
from pos.domain.models import Tender, Txn_line, to_rupees
from pos.reports.reconciliation import reconcile_till
from pos.till.sale_service import SalesStore


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="RET-CP-02 POS CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    # subcommand 1: create a quick sale
    sale_cmd = sub.add_parser("sale", help="Create a sale")
    sale_cmd.add_argument("--sku", required=True, help="SKU ID")
    sale_cmd.add_argument("--qty", type=int, required=True, help="Quantity")
    sale_cmd.add_argument("--price", type=int, required=True, help="Unit price in paise")
    sale_cmd.add_argument("--discount", type=float, default=0.0, help="Line discount pct")
    sale_cmd.add_argument("--tax", type=int, default=18, help="Tax rate (5, 12, 18, 28)")
    sale_cmd.add_argument("--cash", type=int, required=True, help="Cash tendered in paise")

    # subcommand 2: quick end of day reconciliation check
    rec_cmd = sub.add_parser("reconcile", help="Run EOD reconciliation")
    rec_cmd.add_argument("--sales", type=int, required=True, help="Total completed sales in paise")
    rec_cmd.add_argument("--refunds", type=int, default=0, help="Total refunds in paise")
    rec_cmd.add_argument("--tenders", type=int, required=True, help="Total tenders in paise")
    rec_cmd.add_argument("--change", type=int, default=0, help="Total change given in paise")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        if args.command == "sale":
            store = SalesStore()
            line = Txn_line("cli-1", 1, args.sku, args.qty, args.price, args.discount, args.tax, 0)
            tender = Tender("cli-1", 1, "cash", args.cash)
            res = store.create_sale("C01", [line], [tender], txn_id="cli-1")
            txn = res["txn"]
            print(f"Sale OK | Total: {to_rupees(txn.grand_total)} INR | Change: {to_rupees(res['change'])} INR")

        elif args.command == "reconcile":
            res = reconcile_till(
                Config.STORE_ID,
                Config.TILL_ID,
                date.today(),
                [args.sales],
                [args.refunds],
                [args.tenders],
                [args.change],
            )
            print(f"EOD Difference: {res['difference_inr']} INR | Exceptions: {len(res['exceptions'])}")

        return 0
    except (PosError, ValueError) as err:
        print(f"Error: {err}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
