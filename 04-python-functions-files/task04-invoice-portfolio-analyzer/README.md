# Invoice Portfolio Analyzer v0.3

## Purpose
A command-line Python program that reads invoices from a CSV file, validates every row, calculates the balance and status of each invoice, and saves a portfolio summary as a JSON report. All data is synthetic and amounts are in MKD.

## Project structure
```text
invoice-portfolio-analyzer-v03/
├── main.py            # entry point, error handling, console output
├── file_io.py         # load_invoices (CSV in) and save_report (JSON out)
├── invoice_rules.py   # validate_invoice, calculate_balance, classify_invoice, summarize_invoices
├── data/
│   └── invoices.csv   # synthetic six-row fixture
├── outputs/
│   └── summary.json   # generated report
├── tests.md           # acceptance test evidence (T01-T09)
└── .gitignore
```

## Requirements
- Python 3
- No external libraries

## How to run
From this folder:

```bash
python main.py
```

On macOS/Linux you can also use `python3 main.py`. The input path and output path are the constants `INPUT_FILE` and `OUTPUT_FILE` in `main.py`.

## CSV format
Required columns: `invoice_id, customer, total_amount, paid_amount, days_overdue`

## Validation rules
- All five columns must exist in the header.
- `invoice_id` and `customer` must not be empty, and `invoice_id` must be unique.
- `total_amount`, `paid_amount` and `days_overdue` must be whole numbers.
- `total_amount`, `paid_amount` and `days_overdue` cannot be negative.
- `paid_amount` cannot be bigger than `total_amount`.
- If any row is invalid, the whole file is rejected, an error with the CSV row number is printed, the exit code is 1, and no new JSON report is written.

## Business rules
- Outstanding balance = `total_amount - paid_amount`
- Balance is 0 -> **PAID** (even if `days_overdue` is greater than 0)
- Otherwise `days_overdue > 0` -> **OVERDUE**
- Otherwise -> **UNPAID**
- All totals are calculated from the validated rows at runtime. Nothing is hardcoded.

## Expected result for the provided fixture
- Invoice count: 6
- Total invoiced: 55,300 MKD
- Total paid: 21,300 MKD
- Total outstanding: 34,000 MKD
- Overdue outstanding: 19,000 MKD
- Status counts: PAID 2, OVERDUE 3, UNPAID 1

## Tests
See [tests.md](tests.md) for the evidence of T01-T09 (all PASS).

## Reflection: improvements from v0.2
- v0.2 was one script with hardcoded data. v0.3 reads the data from a CSV file and writes the result to JSON.
- The code is split into modules by responsibility (rules, file handling, entry point), so each function has one job and is easier to test.
- Errors are now handled with exceptions. The program prints a clear message with the CSV row number, exits with code 1, and does not generate a misleading report.
- The status rules were simplified to PAID, OVERDUE and UNPAID according to the v0.3 specification.
- After testing T01-T09, I improved the error handling: every error message now includes the CSV row number, empty CSV files are rejected with a clear message, and blank invoice IDs (spaces only) are not accepted.
