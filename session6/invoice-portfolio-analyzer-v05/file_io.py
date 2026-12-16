import csv
import json

from models import Invoice, InvoicePortfolio

REQUIRED_COLUMNS = ["invoice_id", "customer", "total_amount", "paid_amount", "days_overdue"]


def parse_whole_number(text, name):
    try:
        return int(text.strip())
    except (ValueError, AttributeError):
        raise ValueError(f"{name} must be a whole number")


def load_portfolio(path):
    portfolio = InvoicePortfolio()
    try:
        with open(path, newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None or any(c not in reader.fieldnames for c in REQUIRED_COLUMNS):
                raise ValueError(f"CSV must contain columns: {', '.join(REQUIRED_COLUMNS)}")
            for row_number, row in enumerate(reader, start=2):
                invoice_id = (row.get("invoice_id") or "?").strip()
                try:
                    invoice = Invoice(
                        invoice_id=row["invoice_id"],
                        customer=row["customer"],
                        total_amount=parse_whole_number(row["total_amount"], "total_amount"),
                        paid_amount=parse_whole_number(row["paid_amount"], "paid_amount"),
                        days_overdue=parse_whole_number(row["days_overdue"], "days_overdue"),
                    )
                    portfolio.add_invoice(invoice)
                except (ValueError, TypeError, AttributeError) as error:
                    raise ValueError(f"row {row_number} ({invoice_id}): {error}")
    except FileNotFoundError:
        raise ValueError(f"input file not found: {path}")
    except PermissionError:
        raise ValueError(f"cannot read input file: {path}")
    return portfolio


def export_report(report, path):
    try:
        with open(path, "w", encoding="utf-8") as file:
            json.dump(report, file, indent=2)
    except (OSError, TypeError) as error:
        raise ValueError(f"cannot write output file: {path} ({error})")
