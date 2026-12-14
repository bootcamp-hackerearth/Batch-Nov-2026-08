import unittest
from types import SimpleNamespace

from pos.reports.reconciliation import reconcile_day


class TestReconciliation(unittest.TestCase):

    def test_matching_amounts(self):
        transactions = [
            SimpleNamespace(status="completed", grand_total=100000),
            SimpleNamespace(status="completed", grand_total=50000)
        ]

        refunds = [10000]

        tenders = [
            SimpleNamespace(amount=150000)
        ]

        result = reconcile_day(transactions, refunds, tenders, 10000)

        self.assertEqual(result["expected_amount"], 140000)
        self.assertEqual(result["actual_amount"], 140000)
        self.assertTrue(result["matched"])

    def test_mismatch_amounts(self):
        transactions = [
            SimpleNamespace(status="completed", grand_total=100000)
        ]

        refunds = [10000]

        tenders = [
            SimpleNamespace(amount=80000)
        ]

        result = reconcile_day(transactions, refunds, tenders, 0)

        self.assertEqual(result["difference"], 10000)
        self.assertFalse(result["matched"])


if __name__ == "__main__":
    unittest.main()