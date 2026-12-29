import unittest
from datetime import date

from pos.domain.models import Transaction
from pos.domain.sales import void_transaction


class TestSales(unittest.TestCase):

    def setUp(self):
        self.today = date.today()

        self.txn = Transaction(
            txn_id="TXN101",
            store_id="S001",
            till_id="T01",
            cashier_id="C01",
            business_date=self.today,
            status="completed",
            subtotal=10000,
            discount_total=0,
            tax_total=500,
            grand_total=10500,
            offline=False
        )

    def test_successful_void(self):
        result = void_transaction(self.txn, "M001", self.today)

        self.assertEqual(result["status"], "voided")
        self.assertEqual(result["manager_id"], "M001")

    def test_void_without_manager(self):
        with self.assertRaises(ValueError):
            void_transaction(self.txn, "", self.today)

    def test_void_on_another_day(self):
        another_day = date(2026, 12, 2)

        with self.assertRaises(ValueError):
            void_transaction(self.txn, "M001", another_day)


if __name__ == "__main__":
    unittest.main()