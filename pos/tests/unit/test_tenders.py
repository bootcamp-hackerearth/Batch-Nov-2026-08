import unittest
from pos.domain.models import Tender
from pos.domain.tenders import validate_tenders


class TestTenders(unittest.TestCase):
    def test_valid_cash_and_card(self):
        tenders = [
            Tender(txn_id="TXN-1", seq=2, method="cash", amount=10000),
            Tender(txn_id="TXN-1", seq=1, method="card", amount=15000, reference="tok_123"),
        ]
        result = validate_tenders(20000, tenders)

        self.assertTrue(result["valid"])
        self.assertEqual(result["total"], 25000)
        self.assertEqual(result["cash_due"], 5000)
        self.assertEqual(result["change"], 5000)
        self.assertEqual([t.seq for t in result["sorted_tenders"]], [1, 2])


    def test_tender_short(self):
        tenders = [Tender(txn_id="TXN-1", seq=1, method="cash", amount=5000)]
        with self.assertRaises(ValueError):
            validate_tenders(10000, tenders)

    def test_non_cash_exceeds_total(self):
        tenders = [Tender(txn_id="TXN-1", seq=1, method="upi", amount=15000, reference="upi_1")]
        with self.assertRaises(ValueError):
            validate_tenders(10000, tenders)

    def test_gift_card_insufficient_balance(self):
        tenders = [
            Tender(txn_id="TXN-1", seq=1, method="gift_card", amount=6000, reference="GC-1"),
            Tender(txn_id="TXN-1", seq=2, method="gift_card", amount=5000, reference="GC-1"),
        ]
        with self.assertRaises(ValueError):
            validate_tenders(11000, tenders, gift_card_balances={"GC-1": 10000})

    
    def test_card_without_token(self):
        tenders = [
            Tender(txn_id="TXN-1", seq=1, method="card", amount=10000)
        ]
        with self.assertRaises(ValueError):
            validate_tenders(10000, tenders)

    def test_card_with_full_number(self):
        tenders = [
            Tender(
                txn_id="TXN-1", seq=1,
                method="card", amount=10000,
                reference="4111222233334444"
            )
        ]
        with self.assertRaises(ValueError):
            validate_tenders(10000, tenders)

    def test_upi_without_reference(self):
        tenders = [
            Tender(txn_id="TXN-1", seq=1, method="upi", amount=10000)
        ]
        with self.assertRaises(ValueError):
            validate_tenders(10000, tenders)



if __name__ == "__main__":
    unittest.main()
