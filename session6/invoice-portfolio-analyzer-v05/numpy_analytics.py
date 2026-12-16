import numpy as np

STATUSES = ["PAID", "OVERDUE", "UNPAID"]


def empty_report():
    return {
        "invoice_count": 0,
        "total_invoiced_mkd": 0,
        "total_paid_mkd": 0,
        "total_outstanding_mkd": 0,
        "overdue_outstanding_mkd": 0,
        "status_counts": {"PAID": 0, "OVERDUE": 0, "UNPAID": 0},
        "average_outstanding_mkd": None,
        "median_outstanding_mkd": None,
        "overdue_invoices": [],
        "ranked_invoices": [],
    }


def build_arrays(invoices):
    ids = np.array([inv.invoice_id for inv in invoices])
    customers = np.array([inv.customer for inv in invoices])
    total = np.array([inv.total_amount for inv in invoices], dtype=np.int64)
    paid = np.array([inv.paid_amount for inv in invoices], dtype=np.int64)
    days = np.array([inv.days_overdue for inv in invoices], dtype=np.int64)
    return ids, customers, total, paid, days


def summarize_portfolio(invoices):
    records = list(invoices)
    if not records:
        return empty_report()

    ids, customers, total, paid, days = build_arrays(records)
    balance = total - paid
    status = np.where(balance == 0, "PAID", np.where(days > 0, "OVERDUE", "UNPAID"))
    overdue_mask = (balance > 0) & (days > 0)
    order = np.lexsort((ids, -balance))

    overdue_invoices = [
        {
            "invoice_id": str(ids[i]),
            "customer": str(customers[i]),
            "balance_mkd": int(balance[i]),
            "days_overdue": int(days[i]),
        }
        for i in np.flatnonzero(overdue_mask)
    ]
    ranked_invoices = [
        {"invoice_id": str(ids[i]), "balance_mkd": int(balance[i])}
        for i in order
    ]

    return {
        "invoice_count": int(ids.size),
        "total_invoiced_mkd": int(total.sum()),
        "total_paid_mkd": int(paid.sum()),
        "total_outstanding_mkd": int(balance.sum()),
        "overdue_outstanding_mkd": int(balance[overdue_mask].sum()),
        "status_counts": {name: int(np.sum(status == name)) for name in STATUSES},
        "average_outstanding_mkd": round(float(balance.mean()), 2),
        "median_outstanding_mkd": float(np.median(balance)),
        "overdue_invoices": overdue_invoices,
        "ranked_invoices": ranked_invoices,
    }
