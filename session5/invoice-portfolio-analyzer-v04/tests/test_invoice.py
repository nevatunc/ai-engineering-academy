import json
import os
import tempfile
import unittest

from file_io import export_summary, load_portfolio
from models import Invoice
from portfolio import InvoicePortfolio


def make_portfolio():
    portfolio = InvoicePortfolio()
    portfolio.add_invoice(Invoice("INV-101", "Northwind", 12000, 12000, 0))
    portfolio.add_invoice(Invoice("INV-102", "Delta", 8000, 3000, 12))
    portfolio.add_invoice(Invoice("INV-103", "Atlas", 9000, 0, 5))
    portfolio.add_invoice(Invoice("INV-104", "Novus", 15000, 0, 0))
    portfolio.add_invoice(Invoice("INV-105", "Orion", 4500, 4500, 7))
    portfolio.add_invoice(Invoice("INV-106", "Helios", 6800, 1800, 30))
    return portfolio


class InvoiceTests(unittest.TestCase):
    def test_load_csv_matches_expected_totals(self):
        portfolio = load_portfolio("data/invoices.csv")
        self.assertEqual(portfolio.invoice_count, 6)
        self.assertEqual(portfolio.total_invoiced, 55300)
        self.assertEqual(portfolio.total_paid, 21300)
        self.assertEqual(portfolio.total_outstanding, 34000)
        self.assertEqual(portfolio.overdue_outstanding, 19000)
        self.assertEqual(portfolio.status_counts, {"PAID": 2, "OVERDUE": 3, "UNPAID": 1})

    def test_payment_settles_invoice_and_updates_totals(self):
        portfolio = make_portfolio()
        portfolio.get_invoice("INV-102").apply_payment(5000)
        self.assertEqual(portfolio.get_invoice("INV-102").balance, 0)
        self.assertEqual(portfolio.get_invoice("INV-102").status, "PAID")
        self.assertEqual(portfolio.total_paid, 26300)
        self.assertEqual(portfolio.total_outstanding, 29000)
        self.assertEqual(portfolio.overdue_outstanding, 14000)
        self.assertEqual(portfolio.status_counts, {"PAID": 3, "OVERDUE": 2, "UNPAID": 1})
        self.assertEqual(portfolio.total_paid + portfolio.total_outstanding, portfolio.total_invoiced)

    def test_overpayment_rejected_and_state_unchanged(self):
        portfolio = make_portfolio()
        with self.assertRaises(ValueError):
            portfolio.get_invoice("INV-101").apply_payment(1)
        self.assertEqual(portfolio.total_paid, 21300)

    def test_invalid_payments_rejected(self):
        invoice = Invoice("INV-1", "Test", 1000, 0, 0)
        for bad in [0, -5, 10.5, "100", True]:
            with self.assertRaises(ValueError):
                invoice.apply_payment(bad)
        self.assertEqual(invoice.paid_amount, 0)

    def test_invalid_invoice_rejected(self):
        with self.assertRaises(ValueError):
            Invoice("INV-1", "Test", 1000, 2000, 0)
        with self.assertRaises(ValueError):
            Invoice("INV-1", "Test", 1000, 0, -1)
        with self.assertRaises(ValueError):
            Invoice("", "Test", 1000, 0, 0)

    def test_duplicate_invoice_rejected(self):
        portfolio = make_portfolio()
        with self.assertRaises(ValueError):
            portfolio.add_invoice(Invoice("INV-101", "Other", 100, 0, 0))
        self.assertEqual(portfolio.invoice_count, 6)

    def test_unknown_invoice_lookup(self):
        with self.assertRaises(KeyError):
            make_portfolio().get_invoice("INV-999")

    def test_paid_invoice_with_overdue_days_is_paid(self):
        self.assertEqual(Invoice("INV-1", "Test", 1000, 1000, 10).status, "PAID")

    def test_empty_portfolio(self):
        portfolio = InvoicePortfolio()
        self.assertEqual(portfolio.invoice_count, 0)
        self.assertEqual(portfolio.total_invoiced, 0)
        self.assertEqual(portfolio.status_counts, {"PAID": 0, "OVERDUE": 0, "UNPAID": 0})

    def test_export_contains_current_state(self):
        portfolio = make_portfolio()
        portfolio.get_invoice("INV-102").apply_payment(5000)
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "summary.json")
            export_summary(portfolio, path)
            with open(path, encoding="utf-8") as file:
                data = json.load(file)
        self.assertEqual(data["total_paid_mkd"], 26300)
        self.assertEqual(data["status_counts"]["PAID"], 3)

    def test_missing_input_file(self):
        with self.assertRaises(ValueError):
            load_portfolio("data/missing.csv")


if __name__ == "__main__":
    unittest.main()
