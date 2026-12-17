import unittest
from pos.domain.returns import (
    create_return,
    create_no_receipt_return,
    validate_return_window
)
from datetime import date, timedelta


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

    def test_return_within_30_days(self):
        sale_date = date.today() - timedelta(days=20)
        self.assertTrue(validate_return_window(sale_date))

    def test_return_on_30th_day(self):
        sale_date = date.today() - timedelta(days=30)
        self.assertTrue(validate_return_window(sale_date))

    def test_return_after_30_days(self):
        sale_date = date.today() - timedelta(days=31)

        with self.assertRaises(ValueError):
            validate_return_window(sale_date)

    def test_return_quantity_limit(self):
        original_lines = [
            {
                "line_no": 1,
                "qty": 2,
                "unit_price": 10000
            }
        ]

        with self.assertRaises(ValueError):
            create_return("TXN-001", original_lines, 1, 3)


if __name__ == "__main__":
    unittest.main()
