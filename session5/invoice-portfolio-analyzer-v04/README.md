# Invoice Portfolio Analyzer v0.4

Object-oriented refactor of the v0.3 invoice analyzer. Uses synthetic data only.

## Structure

- `models.py` - `Invoice`: validates data, computes `balance` and `status`, applies payments safely
- `portfolio.py` - `InvoicePortfolio`: holds many `Invoice` objects (composition) and computes totals
- `file_io.py` - CSV import and JSON export, `InvoiceInput` dataclass
- `main.py` - runs the full demo
- `tests/test_invoice.py` - unit tests

## Composition

`InvoicePortfolio` contains `Invoice` objects. It does not inherit from `Invoice`.

## Run

```
python3 main.py
python3 -m unittest -v
```
