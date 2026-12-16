import csv
import json
from pathlib import Path

from models import Invoice
from portfolio import InvoicePortfolio


def load_portfolio(path):
    required_columns = {"invoice_id", "customer", "total_amount", "paid_amount", "days_overdue"}
    portfolio = InvoicePortfolio()
    with Path(path).open("r", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None:
            raise ValueError("CSV file is empty (no header row)")
        missing = required_columns.difference(reader.fieldnames)
        if missing:
            raise ValueError(f"Missing CSV column: {sorted(missing)[0]}")
        for row_number, row in enumerate(reader, start=2):
            try:
                invoice = Invoice(
                    row["invoice_id"].strip(),
                    row["customer"].strip(),
                    int(row["total_amount"]),
                    int(row["paid_amount"]),
                    int(row["days_overdue"]),
                )
                portfolio.add_invoice(invoice)
            except (ValueError, AttributeError, TypeError) as error:
                raise ValueError(f"Invalid invoice data in CSV row {row_number}: {error}") from error
    return portfolio


def save_report(portfolio, path):
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8") as output:
        json.dump(portfolio.to_report(), output, indent=2, ensure_ascii=False)
