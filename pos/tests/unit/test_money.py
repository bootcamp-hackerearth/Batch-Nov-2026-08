import unittest
from pos.domain.totals import format_money


class TestMoney(unittest.TestCase):

    def test_money_format(self):
        self.assertEqual(format_money(10000), "₹100.00")

    def test_decimal_amount(self):
        self.assertEqual(format_money(25550), "₹255.50")

    def test_invalid_amount(self):
        with self.assertRaises(ValueError):
            format_money(-100)


if __name__ == "__main__":
    unittest.main()