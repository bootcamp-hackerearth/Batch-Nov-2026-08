import unittest
from pos.domain.returns import create_no_receipt_return


class TestReturns(unittest.TestCase):

    def test_valid_return(self):
        result = create_no_receipt_return("9876543210", 50000, 0)
        self.assertEqual(result["refund_amount"], 50000)
        self.assertIsNone(result["approval"])

    def test_manager_approval(self):
        result = create_no_receipt_return(
            "9876543210", 150000, 0, "1234", "MGR-01"
        )
        self.assertEqual(result["approval"]["manager_id"], "MGR-01")

    def test_daily_limit(self):
        with self.assertRaises(ValueError):
            create_no_receipt_return("9876543210", 30000, 180000)

    def test_missing_mobile(self):
        with self.assertRaises(ValueError):
            create_no_receipt_return("", 50000, 0)

    def test_missing_manager_approval(self):
        with self.assertRaises(ValueError):
            create_no_receipt_return("9876543210", 150000, 0)


if __name__ == "__main__":
    unittest.main()