class InvoicePortfolio:
    def __init__(self):
        self._invoices = {}

    def add_invoice(self, invoice):
        if invoice.invoice_id in self._invoices:
            raise ValueError(f"duplicate invoice id: {invoice.invoice_id}")
        self._invoices[invoice.invoice_id] = invoice

    def get_invoice(self, invoice_id):
        if invoice_id not in self._invoices:
            raise KeyError(f"unknown invoice id: {invoice_id}")
        return self._invoices[invoice_id]

    def apply_payment(self, invoice_id, amount):
        self.get_invoice(invoice_id).apply_payment(amount)

    @property
    def invoice_count(self):
        return len(self._invoices)

    @property
    def total_invoiced(self):
        return sum(inv.total_amount for inv in self._invoices.values())

    @property
    def total_paid(self):
        return sum(inv.paid_amount for inv in self._invoices.values())

    @property
    def total_outstanding(self):
        return sum(inv.balance for inv in self._invoices.values())

    @property
    def overdue_outstanding(self):
        return sum(inv.balance for inv in self._invoices.values() if inv.status == "OVERDUE")

    @property
    def status_counts(self):
        counts = {"PAID": 0, "OVERDUE": 0, "UNPAID": 0}
        for inv in self._invoices.values():
            counts[inv.status] += 1
        return counts

    def summary(self):
        return {
            "invoice_count": self.invoice_count,
            "total_invoiced_mkd": self.total_invoiced,
            "total_paid_mkd": self.total_paid,
            "total_outstanding_mkd": self.total_outstanding,
            "overdue_outstanding_mkd": self.overdue_outstanding,
            "status_counts": self.status_counts,
        }
