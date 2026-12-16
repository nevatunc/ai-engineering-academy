class Invoice:
    def __init__(self, invoice_id, customer, total_amount, paid_amount, days_overdue):
        if not isinstance(invoice_id, str) or not invoice_id.strip():
            raise ValueError("Invoice ID must be a non-empty string")
        if not isinstance(customer, str) or not customer.strip():
            raise ValueError("Customer must be a non-empty string")
        self._validate_money(total_amount, "Total amount")
        self._validate_money(paid_amount, "Paid amount")
        if paid_amount > total_amount:
            raise ValueError("Paid amount cannot exceed total amount")
        if isinstance(days_overdue, bool) or not isinstance(days_overdue, int) or days_overdue < 0:
            raise ValueError("Days overdue must be a non-negative integer")
        self._invoice_id = invoice_id.strip()
        self._customer = customer.strip()
        self._total_amount = total_amount
        self._paid_amount = paid_amount
        self._days_overdue = days_overdue

    @staticmethod
    def _validate_money(value, field):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{field} must be a non-negative whole integer in MKD")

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
        self._validate_money(amount, "Payment")
        if amount == 0:
            raise ValueError("Payment must be positive")
        if amount > self.balance:
            raise ValueError("Payment cannot exceed current balance")
        self._paid_amount += amount

    def to_dict(self):
        return {
            "invoice_id": self.invoice_id,
            "customer": self.customer,
            "total_amount_mkd": self.total_amount,
            "paid_amount_mkd": self.paid_amount,
            "balance_mkd": self.balance,
            "days_overdue": self.days_overdue,
            "status": self.status,
        }
