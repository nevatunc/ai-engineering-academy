# Invoice Portfolio Pandas Analytics v0.6

Adds a Pandas pipeline that cleans a dirty invoice CSV, rejects bad rows with reasons, and reports on the valid ones. Uses synthetic data only.

## Files

- `pandas_pipeline.py` - loading, validation, derived columns, summary and report writing
- `models.py` - v0.5 `Invoice` and `InvoicePortfolio`, used to double-check the Pandas totals
- `main.py` - runs the pipeline and prints the results
- `data/invoices_raw.csv` - 10 rows (6 valid, 4 bad)
- `data/invoices_clean.csv` - the 6 reference invoices
- `reports/` - generated output
- `tests/test_pandas_pipeline.py` - unit tests

## Cleaning policy

- Text columns are read as strings and stripped of spaces
- Required columns must exist, otherwise a clear error is raised
- Amounts must be whole, non-negative numbers; missing or malformed values are rejected, never replaced with 0
- Paid amount cannot be greater than total
- Duplicate invoice IDs: the first row is kept, later rows are rejected
- Every rejected row is saved with its CSV line number (header is line 1) and a reason

## Why four rows are rejected

| Line | Invoice | Reason |
|------|---------|--------|
| 8 | INV-103 | duplicate invoice ID |
| 9 | INV-107 | missing total_mkd |
| 10 | INV-108 | paid_mkd greater than total_mkd |
| 11 | INV-109 | invalid numeric total_mkd |

## Results

Invoiced 55,300, paid 21,300, outstanding 34,000, overdue outstanding 19,000. Statuses: PAID 2, OVERDUE 3, UNPAID 1. These match the v0.5 object model.

## Run

```
pip install -r requirements.txt
python3 main.py
python3 -m unittest -v
```
