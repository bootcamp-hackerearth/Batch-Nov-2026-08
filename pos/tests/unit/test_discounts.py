import unittest

from pos.domain.discounts import (
    calculate_line_discount,
    validate_total_discount
)


class TestDiscounts(unittest.TestCase):

    def test_line_discount(self):
        result = calculate_line_discount(10000, 10)
        self.assertEqual(result, 1000)

    def test_line_discount_limit(self):
        with self.assertRaises(ValueError):
            calculate_line_discount(10000, 11)

    def test_total_discount(self):
        result = validate_total_discount(100000, 15)
        self.assertEqual(result, 15000)

    def test_total_discount_limit(self):
        with self.assertRaises(ValueError):
            validate_total_discount(100000, 16)


if __name__ == "__main__":
    unittest.main()