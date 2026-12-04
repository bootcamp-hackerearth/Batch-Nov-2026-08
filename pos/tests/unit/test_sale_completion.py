
import unittest
from datetime import date
from pos.domain.models import Transaction, Tender
from pos.domain.sales import complete_sale


class TestSaleCompletion(unittest.TestCase):

    def setUp(self):
        self.txn = Transaction(
            "TXN101", "S001", "T01", "C01",
            date.today(), "open",
            10000, 0, 500, 10500, False
        )

    def test_exact_tender(self):
        tenders = [
            Tender("TXN101", 1, "cash", 10500)
        ]

        result = complete_sale(self.txn, tenders)
        self.assertEqual(result["status"], "completed")

    def test_tender_short(self):
        tenders = [
            Tender("TXN101", 1, "cash", 10000)
        ]

        with self.assertRaises(ValueError):
            complete_sale(self.txn, tenders)

    def test_tender_exceeds_total(self):
        tenders = [
            Tender("TXN101", 1, "cash", 11000)
        ]

        with self.assertRaises(ValueError):
            complete_sale(self.txn, tenders)


if __name__ == "__main__":
    unittest.main()
