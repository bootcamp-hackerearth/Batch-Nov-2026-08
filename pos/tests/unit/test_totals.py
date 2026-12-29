import unittest
from datetime import datetime
from decimal import Decimal
from pos.domain.models import TransactionLine, ReturnLine
from pos.domain.totals import calculate_transaction_totals


class TestS1T18(unittest.TestCase):
    def test_t01_transaction_totals(self):
        line = TransactionLine(
            txn_id="TXN-001",
            line_no=1,
            sku_id="SKU-101",
            qty=2,
            unit_price=118000,
            line_discount_pct=Decimal("10"),
            tax_rate=Decimal("18"),
            line_total=0,
        )
        res = calculate_transaction_totals([line])
        self.assertEqual(res["subtotal"], 236000)
        self.assertEqual(res["discount_total"], 23600)
        self.assertEqual(res["grand_total"], 212400)
        self.assertEqual(res["tax_total"], 32400)

    def test_return_line_model(self):
        ret = ReturnLine(
            return_id="RET-001",
            original_txn_id="TXN-001",
            line_no=1,
            qty_returned=1,
            refund_amount=106200,
            created_at=datetime(2026, 12, 1, 16, 0),
        )
        self.assertEqual(ret.qty_returned, 1)
        self.assertEqual(ret.refund_amount, 106200)


if __name__ == "__main__":
    unittest.main()
