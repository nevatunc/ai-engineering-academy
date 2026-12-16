import json
import tempfile
import unittest
from pathlib import Path

from file_io import save_report
from models import Invoice
from portfolio import InvoicePortfolio


def fixture_portfolio():
    rows = [
        ("INV-101", "Northwind", 12000, 12000, 0),
        ("INV-102", "Delta", 8000, 3000, 12),
        ("INV-103", "Atlas", 9000, 0, 5),
        ("INV-104", "Novus", 15000, 0, 0),
        ("INV-105", "Orion", 4500, 4500, 7),
        ("INV-106", "Helios", 6800, 1800, 30),
    ]
    return InvoicePortfolio(Invoice(*row) for row in rows)


class InvoiceTests(unittest.TestCase):
    def test_valid_payment_updates_balance_and_status(self):
        invoice = Invoice("I-1", "Customer", 1000, 200, 3)
        invoice.apply_payment(800)
        self.assertEqual(invoice.balance, 0)
        self.assertEqual(invoice.status, "PAID")

    def test_overpayment_rejected_without_mutation(self):
        invoice = Invoice("I-1", "Customer", 1000, 200, 3)
        with self.assertRaises(ValueError):
            invoice.apply_payment(801)
        self.assertEqual(invoice.paid_amount, 200)

    def test_zero_payment_rejected_without_mutation(self):
        invoice = Invoice("I-1", "Customer", 1000, 200, 3)
        with self.assertRaises(ValueError):
            invoice.apply_payment(0)
        self.assertEqual(invoice.paid_amount, 200)

    def test_negative_payment_rejected_without_mutation(self):
        invoice = Invoice("I-1", "Customer", 1000, 200, 3)
        with self.assertRaises(ValueError):
            invoice.apply_payment(-1)
        self.assertEqual(invoice.paid_amount, 200)

    def test_float_payment_rejected(self):
        with self.assertRaises(ValueError):
            Invoice("I-1", "Customer", 1000, 200, 3).apply_payment(1.5)

    def test_string_payment_rejected(self):
        with self.assertRaises(ValueError):
            Invoice("I-1", "Customer", 1000, 200, 3).apply_payment("10")

    def test_bool_payment_rejected(self):
        with self.assertRaises(ValueError):
            Invoice("I-1", "Customer", 1000, 200, 3).apply_payment(True)

    def test_invalid_invoice_construction_rejected(self):
        invalid = [
            ("", "Customer", 100, 0, 0),
            ("I-1", " ", 100, 0, 0),
            ("I-1", "Customer", -1, 0, 0),
            ("I-1", "Customer", 100, 101, 0),
            ("I-1", "Customer", 100.0, 0, 0),
            ("I-1", "Customer", True, 0, 0),
        ]
        for values in invalid:
            with self.subTest(values=values), self.assertRaises(ValueError):
                Invoice(*values)

    def test_negative_overdue_days_rejected(self):
        with self.assertRaises(ValueError):
            Invoice("I-1", "Customer", 100, 0, -1)

    def test_duplicate_invoice_ids_rejected(self):
        portfolio = InvoicePortfolio([Invoice("I-1", "A", 100, 0, 0)])
        with self.assertRaises(ValueError):
            portfolio.add_invoice(Invoice("I-1", "B", 200, 0, 0))

    def test_unknown_invoice_lookup_rejected(self):
        with self.assertRaises(ValueError):
            InvoicePortfolio().get_invoice("missing")

    def test_fully_paid_invoice_is_paid_even_if_overdue(self):
        self.assertEqual(Invoice("I-1", "Customer", 100, 100, 7).status, "PAID")

    def test_empty_portfolio_totals_are_zero(self):
        portfolio = InvoicePortfolio()
        self.assertEqual(portfolio.to_report()["invoice_count"], 0)
        self.assertEqual(portfolio.total_outstanding, 0)
        self.assertEqual(portfolio.status_counts, {"PAID": 0, "OVERDUE": 0, "UNPAID": 0})

    def test_fixture_initial_totals(self):
        portfolio = fixture_portfolio()
        self.assertEqual(portfolio.invoice_count, 6)
        self.assertEqual(portfolio.total_invoiced, 55300)
        self.assertEqual(portfolio.total_paid, 21300)
        self.assertEqual(portfolio.total_outstanding, 34000)
        self.assertEqual(portfolio.overdue_outstanding, 19000)
        self.assertEqual(portfolio.status_counts, {"PAID": 2, "OVERDUE": 3, "UNPAID": 1})

    def test_payment_scenario_and_json_export(self):
        portfolio = fixture_portfolio()
        portfolio.apply_payment("INV-102", 5000)
        self.assertEqual(portfolio.get_invoice("INV-102").balance, 0)
        self.assertEqual(portfolio.get_invoice("INV-102").status, "PAID")
        self.assertEqual(portfolio.total_paid, 26300)
        self.assertEqual(portfolio.total_outstanding, 29000)
        self.assertEqual(portfolio.overdue_outstanding, 14000)
        self.assertEqual(portfolio.status_counts, {"PAID": 3, "OVERDUE": 2, "UNPAID": 1})
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "summary.json"
            save_report(portfolio, path)
            report = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(report["total_paid_mkd"], 26300)
        self.assertEqual(report["invoices"][1]["balance_mkd"], 0)
        self.assertEqual(report["invoices"][1]["status"], "PAID")


if __name__ == "__main__":
    unittest.main()
