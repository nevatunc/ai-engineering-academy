import json
import unittest

import numpy as np

from file_io import load_portfolio
from numpy_analytics import build_arrays, summarize_portfolio
from models import Invoice


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.portfolio = load_portfolio("data/invoices.csv")

    def test_initial_totals(self):
        report = summarize_portfolio(self.portfolio.invoices)
        self.assertEqual(report["total_invoiced_mkd"], 55300)
        self.assertEqual(report["total_paid_mkd"], 21300)
        self.assertEqual(report["total_outstanding_mkd"], 34000)

    def test_overdue_invoices(self):
        report = summarize_portfolio(self.portfolio.invoices)
        ids = [item["invoice_id"] for item in report["overdue_invoices"]]
        self.assertEqual(ids, ["INV-102", "INV-103", "INV-106"])
        self.assertEqual(report["overdue_outstanding_mkd"], 19000)

    def test_status_counts(self):
        report = summarize_portfolio(self.portfolio.invoices)
        self.assertEqual(report["status_counts"], {"PAID": 2, "OVERDUE": 3, "UNPAID": 1})

    def test_mean_and_median(self):
        report = summarize_portfolio(self.portfolio.invoices)
        self.assertEqual(report["average_outstanding_mkd"], 5666.67)
        self.assertEqual(report["median_outstanding_mkd"], 5000.0)

    def test_ranking_with_ties(self):
        report = summarize_portfolio(self.portfolio.invoices)
        ids = [item["invoice_id"] for item in report["ranked_invoices"]]
        self.assertEqual(ids[:4], ["INV-104", "INV-103", "INV-102", "INV-106"])

    def test_after_payment(self):
        self.portfolio.apply_payment("INV-102", 5000)
        report = summarize_portfolio(self.portfolio.invoices)
        self.assertEqual(self.portfolio.get_invoice("INV-102").status, "PAID")
        self.assertEqual(report["overdue_outstanding_mkd"], 14000)
        self.assertEqual(report["total_paid_mkd"], 26300)
        self.assertEqual(report["total_outstanding_mkd"], 29000)
        self.assertEqual(report["status_counts"], {"PAID": 3, "OVERDUE": 2, "UNPAID": 1})

    def test_empty_portfolio(self):
        report = summarize_portfolio([])
        self.assertEqual(report["invoice_count"], 0)
        self.assertEqual(report["total_invoiced_mkd"], 0)
        self.assertIsNone(report["average_outstanding_mkd"])
        self.assertIsNone(report["median_outstanding_mkd"])
        self.assertEqual(report["ranked_invoices"], [])

    def test_json_export(self):
        text = json.dumps(summarize_portfolio(self.portfolio.invoices))
        self.assertIn("55300", text)

    def test_invalid_invoice_rejected(self):
        with self.assertRaises(ValueError):
            Invoice("INV-X", "Test", 1000, 5000, 0)

    def test_analytics_does_not_change_invoices(self):
        before = [(i.paid_amount, i.status) for i in self.portfolio.invoices]
        summarize_portfolio(self.portfolio.invoices)
        after = [(i.paid_amount, i.status) for i in self.portfolio.invoices]
        self.assertEqual(before, after)

    def test_arrays_are_aligned(self):
        ids, customers, total, paid, days = build_arrays(self.portfolio.invoices)
        self.assertEqual(len(set(a.shape for a in (ids, customers, total, paid, days))), 1)
        self.assertEqual(total.dtype, np.int64)
        self.assertEqual(list(ids), ["INV-101", "INV-102", "INV-103", "INV-104", "INV-105", "INV-106"])


if __name__ == "__main__":
    unittest.main()
