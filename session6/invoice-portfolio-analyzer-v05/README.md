# Invoice Portfolio NumPy Analytics v0.5

Extends the v0.4 object model with a NumPy analytics module. Uses synthetic data only.

## Problem

Report on a portfolio of invoices (totals, statuses, overdue list, ranking) using vectorized NumPy calculations.

## Architecture

- `models.py` - `Invoice` (validation, balance, status, payments) and `InvoicePortfolio` (composition)
- `file_io.py` - CSV import and JSON export
- `numpy_analytics.py` - builds aligned int64 arrays from invoices and computes the report
- `main.py` - loads data, prints the report, pays INV-102, prints the new report, exports JSON

## Design decisions

- Validation stays in `Invoice`; analytics only reads from it
- Money is stored as whole MKD integers (int64)
- Ranking uses `np.lexsort` (balance descending, invoice ID ascending)
- Empty portfolios return the same report schema with `None` averages
- Final report uses plain Python `int` and `float` so it can be saved as JSON

## Run

```
pip install -r requirements.txt
python3 main.py
python3 -m unittest -v
```
