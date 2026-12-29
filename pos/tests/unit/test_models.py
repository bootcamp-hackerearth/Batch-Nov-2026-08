import unittest
from pos.domain.models import Transaction, TransactionLine, Tender, ApprovalLog


class TestTransactionModels(unittest.TestCase):
    def test_transaction_creation(self):
        txn = Transaction(
            txn_id="TXN-001",
            store_id="S001",
            till_id="T01",
            cashier_id="C01",
            business_date="2026-12-01",
            status="open",
            subtotal=236000,
            discount_total=23600,
            tax_total=32400,
            grand_total=212400,
            offline=False,
            synced_at=None,
        )
        self.assertEqual(txn.txn_id, "TXN-001")
        self.assertEqual(txn.status, "open")
        self.assertEqual(txn.grand_total, 212400)
        self.assertEqual(str(txn), "Transaction TXN-001 | open | total 212400")

    def test_invalid_transaction_status_and_negative_money(self):
        with self.assertRaises(ValueError):
            Transaction(
                "TXN-002", "S001", "T01", "C01",
                "2026-12-01", "invalid",
                10000, 0, 0, 10000, False
            )

        with self.assertRaises(ValueError):
            Transaction(
                "TXN-002", "S001", "T01", "C01",
                "2026-12-01", "open",
                -100, 0, 0, 10000, False
            )

    def test_transaction_line_creation(self):
        line = TransactionLine(
            txn_id="TXN-001",
            line_no=1,
            sku_id="SKU-101",
            qty=2,
            unit_price=118000,
            line_discount_pct=10,
            tax_rate=18,
            line_total=212400,
        )
        self.assertEqual(line.line_no, 1)
        self.assertEqual(line.qty, 2)
        self.assertEqual(str(line), "Line 1: SKU-101 x2 @ 118000")

    def test_invalid_quantity_and_discount(self):
        with self.assertRaises(ValueError):
            TransactionLine("TXN-001", line_no=1, sku_id="SKU-101", qty=0, unit_price=10000)
        with self.assertRaises(ValueError):
            TransactionLine("TXN-001", line_no=1, sku_id="SKU-101", qty=1, unit_price=10000, line_discount_pct=120)

    def test_tender_creation_and_pci_dss_validation(self):
        cash_tender = Tender(txn_id="TXN-001", seq=1, method="cash", amount=100000)
        card_tender = Tender(txn_id="TXN-001", seq=2, method="card", amount=112400, reference="tok_gw_98765")
        self.assertEqual(str(cash_tender), "Tender 1: cash 100000")
        self.assertEqual(card_tender.reference, "tok_gw_98765")

        # Raw 16-digit card number must be rejected (PCI-DSS R-07)
        with self.assertRaises(ValueError):
            Tender(txn_id="TXN-001", seq=3, method="card", amount=50000, reference="4111222233334444")

        # Invalid payment method or zero amount must be rejected
        with self.assertRaises(ValueError):
            Tender(txn_id="TXN-001", seq=3, method="crypto", amount=50000)
        with self.assertRaises(ValueError):
            Tender(txn_id="TXN-001", seq=3, method="cash", amount=0)

    def test_approval_log_creation_and_validation(self):
        log = ApprovalLog(
            id="APR-001",
            txn_id="TXN-001",
            action="discount_override",
            manager_id="MGR-01",
            reason_code="price_match",
        )
        self.assertEqual(str(log), "discount_override on TXN-001 approved by MGR-01")
        self.assertIsNotNone(log.created_at)

        with self.assertRaises(ValueError):
            ApprovalLog(
                id="APR-002",
                txn_id="TXN-001",
                action="unknown_action",
                manager_id="MGR-01",
                reason_code="other"
            )

        with self.assertRaises(ValueError):
            ApprovalLog(
                id="APR-003",
                txn_id="TXN-001",
                action="discount_override",
                manager_id="MGR-01",
                reason_code="invalid_reason"
            )


if __name__ == "__main__":
    unittest.main()
