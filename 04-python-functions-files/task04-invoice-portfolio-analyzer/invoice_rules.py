# invoice_rules.py

def validate_invoice(invoice):
    """Check the information in one invoice."""
    if invoice["invoice_id"] == "":
        raise ValueError("Invoice ID cannot be empty")

    if invoice["customer"] == "":
        raise ValueError("Customer name cannot be empty")

    if invoice["total_amount"] < 0:
        raise ValueError("Total amount cannot be negative")

    if invoice["paid_amount"] < 0:
        raise ValueError("Paid amount cannot be negative")

    if invoice["paid_amount"] > invoice["total_amount"]:
        raise ValueError("Paid amount cannot be bigger than total amount")

    if invoice["days_overdue"] < 0:
        raise ValueError("Days overdue cannot be negative")


def calculate_balance(invoice):
    """Calculate the remaining balance."""
    return invoice["total_amount"] - invoice["paid_amount"]


def classify_invoice(invoice):
    """Return the invoice status."""
    balance = calculate_balance(invoice)

    if balance == 0:
        return "PAID"
    elif invoice["days_overdue"] > 0:
        return "OVERDUE"
    else:
        return "UNPAID"


def summarize_invoices(invoices):
    """Calculate the totals and status counts."""
    report = {
        "invoice_count": len(invoices),
        "total_invoiced_mkd": 0,
        "total_paid_mkd": 0,
        "total_outstanding_mkd": 0,
        "overdue_outstanding_mkd": 0,
        "status_counts": {
            "PAID": 0,
            "OVERDUE": 0,
            "UNPAID": 0
        }
    }

    for invoice in invoices:
        balance = calculate_balance(invoice)
        status = classify_invoice(invoice)

        report["total_invoiced_mkd"] += invoice["total_amount"]
        report["total_paid_mkd"] += invoice["paid_amount"]
        report["total_outstanding_mkd"] += balance
        report["status_counts"][status] += 1

        if status == "OVERDUE":
            report["overdue_outstanding_mkd"] += balance

    return report
