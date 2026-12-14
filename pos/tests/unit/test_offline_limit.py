
import unittest
from datetime import datetime, timedelta
from pos.till.offline_queue import check_offline_limit


class TestOfflineLimit(unittest.TestCase):

    def test_within_limits(self):
        start = datetime.now()
        self.assertTrue(check_offline_limit(100, start))

    def test_transaction_limit(self):
        start = datetime.now()

        with self.assertRaises(ValueError):
            check_offline_limit(5000, start)

    def test_time_limit(self):
        start = datetime.now() - timedelta(hours=4)

        with self.assertRaises(ValueError):
            check_offline_limit(100, start)


if __name__ == "__main__":
    unittest.main()
