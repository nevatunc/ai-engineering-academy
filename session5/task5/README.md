# Invoice Portfolio Analyzer v0.4

## Installation and execution

Requires Python 3. No third-party packages are needed.

```bash
python3 main.py
```

The application loads `data/invoices.csv`, applies the 5,000 MKD payment to INV-102 through the portfolio API, and writes the current portfolio to `outputs/summary.json`.

## Project structure

```text
main.py
models.py
portfolio.py
file_io.py
data/invoices.csv
outputs/summary.json
tests/test_invoice.py
README.md
.gitignore
```

## Class responsibilities

`Invoice` validates invoice data, protects monetary attributes behind read-only properties, computes balance and status, applies payments, and provides a JSON-ready representation.

`InvoicePortfolio` stores invoices, enforces unique IDs, provides lookup and payment operations, and computes portfolio totals and status counts from its current invoices.

`file_io.py` imports CSV records into invoice objects and exports a portfolio report to JSON. `main.py` connects file I/O with the application flow and console output.

## Composition

`InvoicePortfolio` contains `Invoice` objects in its internal invoice collection. It calculates current portfolio values from those objects, so invoice payments are reflected in subsequent summaries and exports.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The suite covers successful and invalid payments, construction validation, negative overdue days, duplicate IDs, unknown lookup, paid status priority, an empty portfolio, required initial totals, and JSON export after payment.

## Expected result verification

The fixture starts with 6 invoices, 55,300 MKD invoiced, 21,300 MKD paid, 34,000 MKD outstanding, 19,000 MKD overdue outstanding, and status counts PAID 2, OVERDUE 3, UNPAID 1. After the application payment to INV-102, the generated report should show its zero balance and PAID status, with 26,300 MKD paid, 29,000 MKD outstanding, 14,000 MKD overdue outstanding, and status counts PAID 3, OVERDUE 2, UNPAID 1. Totals are computed from the portfolio state.
