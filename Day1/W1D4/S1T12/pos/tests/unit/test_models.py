
import unittest

from pos.domain.models import Transaction, TransactionLine


class TestTransaction(unittest.TestCase):

    def test_transaction_creation(self):

        txn = Transaction(
            txn_id="TXN001",
            store_id="S001",
            till_id="T01",
            cashier_id="C101",
            business_date="2026-12-01"
        )

        self.assertEqual(txn.txn_id, "TXN001")
        self.assertEqual(txn.store_id, "S001")
        self.assertEqual(txn.till_id, "T01")
        self.assertEqual(txn.cashier_id, "C101")
        self.assertEqual(txn.status, "open")
        self.assertEqual(txn.grand_total, 0)
        self.assertFalse(txn.offline)
        self.assertIsNone(txn.synced_at)

    def test_transaction_invalid_status(self):

        with self.assertRaises(ValueError):
            Transaction(
                txn_id="TXN001",
                store_id="S001",
                till_id="T01",
                cashier_id="C101",
                business_date="2026-12-01",
                status="invalid"
            )


class TestTransactionLine(unittest.TestCase):

    def test_transaction_line_creation(self):

        line = TransactionLine(
            txn_id="TXN001",
            line_no=1,
            sku_id="sku101",
            qty=2,
            unit_price=10000,
            line_discount_pct=10,
            tax_rate=18,
            line_total=18000
        )

        self.assertEqual(line.txn_id, "TXN001")
        self.assertEqual(line.line_no, 1)
        self.assertEqual(line.sku_id, "SKU101")
        self.assertEqual(line.qty, 2)
        self.assertEqual(line.unit_price, 10000)
        self.assertEqual(line.line_discount_pct, 10)
        self.assertEqual(line.tax_rate, 18)
        self.assertEqual(line.line_total, 18000)

    def test_invalid_quantity(self):

        with self.assertRaises(ValueError):
            TransactionLine(
                txn_id="TXN001",
                line_no=1,
                sku_id="SKU101",
                qty=0,
                unit_price=10000
            )

    def test_invalid_discount(self):

        with self.assertRaises(ValueError):
            TransactionLine(
                txn_id="TXN001",
                line_no=1,
                sku_id="SKU101",
                qty=1,
                unit_price=10000,
                line_discount_pct=120
            )


if __name__ == "__main__":
    unittest.main()
