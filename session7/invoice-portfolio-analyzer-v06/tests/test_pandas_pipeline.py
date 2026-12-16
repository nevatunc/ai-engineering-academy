import json
import os
import tempfile
import unittest

import pandas as pd

from pandas_pipeline import (
    add_derived_columns,
    load_and_validate,
    quality_report,
    summarize_invoices,
    write_reports,
)

RAW = "data/invoices_raw.csv"
HEADER = "invoice_id,customer,total_mkd,paid_mkd,overdue_days\n"


def write_temp(folder, text):
    path = os.path.join(folder, "input.csv")
    with open(path, "w", encoding="utf-8") as file:
        file.write(text)
    return path


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.valid, self.rejected, self.raw_count = load_and_validate(RAW)
        self.summary = summarize_invoices(self.valid)

    def reason_for(self, invoice_id):
        return self.rejected.loc[self.rejected["invoice_id"].str.strip() == invoice_id, "reason"].tolist()

    def test_load_raw(self):
        self.assertEqual(self.raw_count, 10)

    def test_text_normalized(self):
        customer = self.valid.loc[self.valid["invoice_id"] == "INV-102", "customer"].iloc[0]
        self.assertEqual(customer, "Delta")

    def test_duplicate_rejected(self):
        row = self.rejected[self.rejected["source_row"] == 8]
        self.assertEqual(len(row), 1)
        self.assertIn("duplicate invoice_id", row["reason"].iloc[0])
        self.assertEqual(quality_report(self.raw_count, self.valid, self.rejected)["duplicate_ids"], 1)

    def test_missing_total_rejected(self):
        self.assertIn("missing total_mkd", self.reason_for("INV-107")[0])

    def test_overpayment_rejected(self):
        self.assertIn("paid_mkd greater than total_mkd", self.reason_for("INV-108")[0])

    def test_invalid_number_rejected(self):
        self.assertIn("invalid numeric total_mkd", self.reason_for("INV-109")[0])

    def test_cleaning_outcome(self):
        self.assertEqual(len(self.valid), 6)
        self.assertEqual(len(self.rejected), 4)

    def test_totals(self):
        self.assertEqual(self.summary["total_invoiced_mkd"], 55300)
        self.assertEqual(self.summary["total_paid_mkd"], 21300)
        self.assertEqual(self.summary["total_outstanding_mkd"], 34000)
        self.assertEqual(self.summary["overdue_outstanding_mkd"], 19000)

    def test_status_counts(self):
        self.assertEqual(self.summary["status_counts"], {"PAID": 2, "OVERDUE": 3, "UNPAID": 1})

    def test_mean_and_median(self):
        self.assertEqual(self.summary["average_outstanding_mkd"], 5666.67)
        self.assertEqual(self.summary["median_outstanding_mkd"], 5000.0)

    def test_top_outstanding(self):
        top = self.summary["top_outstanding"]
        self.assertEqual(top[0], {"invoice_id": "INV-104", "outstanding_mkd": 15000})
        self.assertEqual(top[1], {"invoice_id": "INV-103", "outstanding_mkd": 9000})

    def test_overdue_ids(self):
        self.assertEqual(self.summary["overdue_invoice_ids"], ["INV-102", "INV-103", "INV-106"])

    def test_missing_column(self):
        with tempfile.TemporaryDirectory() as folder:
            path = write_temp(folder, "invoice_id,customer,total_mkd\nINV-1,A,100\n")
            with self.assertRaises(ValueError) as context:
                load_and_validate(path)
            self.assertIn("paid_mkd", str(context.exception))

    def test_empty_valid_dataset(self):
        with tempfile.TemporaryDirectory() as folder:
            path = write_temp(folder, HEADER + "INV-1,A,,0,0\n")
            valid, rejected, count = load_and_validate(path)
        summary = summarize_invoices(valid)
        self.assertEqual(len(valid), 0)
        self.assertEqual(summary["invoice_count"], 0)
        self.assertEqual(summary["total_invoiced_mkd"], 0)
        self.assertIsNone(summary["average_outstanding_mkd"])
        self.assertIsNone(summary["median_outstanding_mkd"])

    def test_negative_and_float_values_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = write_temp(folder, HEADER + "INV-1,A,100,0,-1\nINV-2,B,100.5,0,0\nINV-3,C,100,-5,0\n")
            valid, rejected, count = load_and_validate(path)
        self.assertEqual(len(valid), 0)
        self.assertEqual(len(rejected), 3)

    def test_export_and_reload(self):
        quality = quality_report(self.raw_count, self.valid, self.rejected)
        summary = {"data_quality": quality, **self.summary}
        with tempfile.TemporaryDirectory() as folder:
            write_reports(self.valid, self.rejected, summary, folder)
            valid = pd.read_csv(os.path.join(folder, "validated_invoices.csv"))
            rejected = pd.read_csv(os.path.join(folder, "rejected_rows.csv"))
            with open(os.path.join(folder, "portfolio_summary.json"), encoding="utf-8") as file:
                data = json.load(file)
        self.assertEqual(len(valid), 6)
        self.assertEqual(len(rejected), 4)
        self.assertEqual(data["invoice_count"], 6)
        self.assertEqual(data["data_quality"]["rejected_rows"], 4)

    def test_source_unchanged_and_derived_columns(self):
        with open(RAW, encoding="utf-8") as file:
            self.assertIn("  Delta  ", file.read())
        derived = add_derived_columns(self.valid)
        self.assertEqual(derived.loc[derived["invoice_id"] == "INV-102", "outstanding_mkd"].iloc[0], 5000)


if __name__ == "__main__":
    unittest.main()
