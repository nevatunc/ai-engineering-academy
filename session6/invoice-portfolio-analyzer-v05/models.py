def check_amount(value, name):
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be a whole number")
    if value < 0:
        raise ValueError(f"{name} cannot be negative")
    return value


def check_text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value.strip()


class Invoice:
    def __init__(self, invoice_id, customer, total_amount, paid_amount, days_overdue):
        self._invoice_id = check_text(invoice_id, "invoice_id")
        self._customer = check_text(customer, "customer")
        self._total_amount = check_amount(total_amount, "total_amount")
        self._paid_amount = check_amount(paid_amount, "paid_amount")
        self._days_overdue = check_amount(days_overdue, "days_overdue")
        if self._paid_amount > self._total_amount:
            raise ValueError("paid_amount cannot be greater than total_amount")

    @property
    def invoice_id(self):
        return self._invoice_id

    @property
    def customer(self):
        return self._customer

    @property
    def total_amount(self):
        return self._total_amount

    @property
    def paid_amount(self):
        return self._paid_amount

    @property
    def days_overdue(self):
        return self._days_overdue

    @property
    def balance(self):
        return self._total_amount - self._paid_amount

    @property
    def status(self):
        if self.balance == 0:
            return "PAID"
        if self._days_overdue > 0:
            return "OVERDUE"
        return "UNPAID"

    def apply_payment(self, amount):
        if isinstance(amount, bool) or not isinstance(amount, int):
            raise ValueError("payment must be a whole number")
        if amount <= 0:
            raise ValueError("payment must be positive")
        if amount > self.balance:
            raise ValueError("payment cannot be greater than the balance")
        self._paid_amount += amount

    def __repr__(self):
        return f"Invoice({self._invoice_id}, {self._customer}, balance={self.balance}, status={self.status})"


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

    @property
    def invoices(self):
        return list(self._invoices.values())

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
