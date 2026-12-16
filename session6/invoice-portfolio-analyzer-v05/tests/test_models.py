import unittest

from file_io import load_portfolio
from models import Invoice, InvoicePortfolio


class ModelTests(unittest.TestCase):
    def test_payment_updates_balance_and_status(self):
        invoice = Invoice("INV-1", "Test", 8000, 3000, 12)
        invoice.apply_payment(5000)
        self.assertEqual(invoice.balance, 0)
        self.assertEqual(invoice.status, "PAID")

    def test_overpayment_rejected(self):
        invoice = Invoice("INV-1", "Test", 1000, 0, 0)
        with self.assertRaises(ValueError):
            invoice.apply_payment(2000)
        self.assertEqual(invoice.paid_amount, 0)

    def test_invalid_values_rejected(self):
        with self.assertRaises(ValueError):
            Invoice("INV-1", "Test", 1000, 2000, 0)
        with self.assertRaises(ValueError):
            Invoice("INV-1", "Test", 1000.5, 0, 0)
        with self.assertRaises(ValueError):
            Invoice("INV-1", "Test", True, 0, 0)
        with self.assertRaises(ValueError):
            Invoice("INV-1", "Test", 1000, 0, -1)

    def test_duplicate_id_rejected(self):
        portfolio = InvoicePortfolio()
        portfolio.add_invoice(Invoice("INV-1", "A", 100, 0, 0))
        with self.assertRaises(ValueError):
            portfolio.add_invoice(Invoice("INV-1", "B", 200, 0, 0))
        self.assertEqual(portfolio.invoice_count, 1)

    def test_csv_loading(self):
        self.assertEqual(load_portfolio("data/invoices.csv").invoice_count, 6)


if __name__ == "__main__":
    unittest.main()
