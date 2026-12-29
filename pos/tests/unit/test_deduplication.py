import unittest

from pos.sync.deduplication import deduplicate


class TestDeduplication(unittest.TestCase):

    def test_duplicate_transaction(self):
        batch = [
            {"txn_id": "T101"}
        ]

        result = deduplicate(batch, {"T101"})

        self.assertEqual(result["duplicates"], ["T101"])

    def test_missing_transaction_id(self):
        batch = [
            {"lines": [], "grand_total": 0}
        ]

        result = deduplicate(batch, set())

        self.assertEqual(len(result["rejected"]), 1)

    def test_batch_limit(self):
        batch = [{}] * 501

        with self.assertRaises(ValueError):
            deduplicate(batch, set())


if __name__ == "__main__":
    unittest.main()