class InvoicePortfolio:
    def __init__(self, invoices=None):
        self._invoices = {}
        for invoice in invoices or []:
            self.add_invoice(invoice)

    def add_invoice(self, invoice):
        from models import Invoice

        if not isinstance(invoice, Invoice):
            raise ValueError("Portfolio entries must be Invoice objects")
        if invoice.invoice_id in self._invoices:
            raise ValueError(f"Duplicate invoice ID: {invoice.invoice_id}")
        self._invoices[invoice.invoice_id] = invoice

    def get_invoice(self, invoice_id):
        try:
            return self._invoices[invoice_id]
        except KeyError as error:
            raise ValueError(f"Unknown invoice ID: {invoice_id}") from error

    def apply_payment(self, invoice_id, amount):
        invoice = self.get_invoice(invoice_id)
        invoice.apply_payment(amount)
        return invoice

    @property
    def invoice_count(self):
        return len(self._invoices)

    @property
    def total_invoiced(self):
        return sum(invoice.total_amount for invoice in self._invoices.values())

    @property
    def total_paid(self):
        return sum(invoice.paid_amount for invoice in self._invoices.values())

    @property
    def total_outstanding(self):
        return sum(invoice.balance for invoice in self._invoices.values())

    @property
    def overdue_outstanding(self):
        return sum(invoice.balance for invoice in self._invoices.values() if invoice.status == "OVERDUE")

    @property
    def status_counts(self):
        counts = {"PAID": 0, "OVERDUE": 0, "UNPAID": 0}
        for invoice in self._invoices.values():
            counts[invoice.status] += 1
        return counts

    def to_report(self):
        return {
            "invoice_count": self.invoice_count,
            "total_invoiced_mkd": self.total_invoiced,
            "total_paid_mkd": self.total_paid,
            "total_outstanding_mkd": self.total_outstanding,
            "overdue_outstanding_mkd": self.overdue_outstanding,
            "status_counts": self.status_counts,
            "invoices": [invoice.to_dict() for invoice in self._invoices.values()],
        }
