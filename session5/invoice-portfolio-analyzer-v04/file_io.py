import csv
import json
from dataclasses import dataclass

from models import Invoice
from portfolio import InvoicePortfolio

REQUIRED_COLUMNS = ["invoice_id", "customer", "total_amount", "paid_amount", "days_overdue"]


@dataclass(frozen=True)
class InvoiceInput:
    invoice_id: str
    customer: str
    total_amount: int
    paid_amount: int
    days_overdue: int


def parse_row(row):
    return InvoiceInput(
        invoice_id=row["invoice_id"].strip(),
        customer=row["customer"].strip(),
        total_amount=int(row["total_amount"]),
        paid_amount=int(row["paid_amount"]),
        days_overdue=int(row["days_overdue"]),
    )


def load_portfolio(path):
    portfolio = InvoicePortfolio()
    try:
        with open(path, newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None or any(c not in reader.fieldnames for c in REQUIRED_COLUMNS):
                raise ValueError(f"CSV must contain columns: {', '.join(REQUIRED_COLUMNS)}")
            for row_number, row in enumerate(reader, start=2):
                try:
                    data = parse_row(row)
                    portfolio.add_invoice(Invoice(**vars(data)))
                except (ValueError, TypeError, AttributeError) as error:
                    invoice_id = (row.get("invoice_id") or "?").strip()
                    raise ValueError(f"row {row_number} ({invoice_id}): {error}")
    except FileNotFoundError:
        raise ValueError(f"input file not found: {path}")
    except PermissionError:
        raise ValueError(f"cannot read input file: {path}")
    return portfolio


def export_summary(portfolio, path):
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(portfolio.summary(), file, indent=2)
    except OSError as error:
        raise ValueError(f"cannot write output file: {path} ({error})")
