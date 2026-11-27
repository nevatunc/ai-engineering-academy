# file_io.py

import csv
import json
from pathlib import Path
from invoice_rules import validate_invoice


def load_invoices(path):
    """Read invoice records from a CSV file."""
    invoices = []
    invoice_ids = set()

    with Path(path).open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError("CSV file is empty (no header row)")

        required_columns = [
            "invoice_id",
            "customer",
            "total_amount",
            "paid_amount",
            "days_overdue"
        ]

        for column in required_columns:
            if column not in reader.fieldnames:
                raise ValueError("Missing CSV column: " + column)

        for row_number, row in enumerate(reader, start=2):
            try:
                invoice = {
                    "invoice_id": row["invoice_id"].strip(),
                    "customer": row["customer"].strip(),
                    "total_amount": int(row["total_amount"]),
                    "paid_amount": int(row["paid_amount"]),
                    "days_overdue": int(row["days_overdue"])
                }

                validate_invoice(invoice)

                if invoice["invoice_id"] in invoice_ids:
                    raise ValueError("Duplicate invoice ID")

                invoice_ids.add(invoice["invoice_id"])
                invoices.append(invoice)

            except ValueError as error:
                raise ValueError(
                    "Invalid invoice data in CSV row "
                    + str(row_number) + ": " + str(error)
                )

    return invoices


def save_report(report, path):
    """Write the summary to a JSON file."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)
