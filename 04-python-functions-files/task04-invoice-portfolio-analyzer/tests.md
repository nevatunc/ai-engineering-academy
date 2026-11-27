# Session 04 - Acceptance Test Results

All tests were run with `python main.py` using temporary copies of the CSV. The original fixture `data/invoices.csv` was not changed. `H` below means the header line `invoice_id,customer,total_amount,paid_amount,days_overdue`.

| Test | Input (CSV rows after `H`) | Expected | Observed | Result |
|---|---|---|---|---|
| T01 | Provided six-row fixture | All eight metrics match | Count 6; invoiced 55,300; paid 21,300; outstanding 34,000; overdue outstanding 19,000; PAID 2, OVERDUE 3, UNPAID 1 | PASS |
| T02 | `X-1,Test,5000,5000,7` | PAID | `PAID: 1`; outstanding 0 | PASS |
| T03 | `X-1,Test,5000,1000,0` | UNPAID | `UNPAID: 1`; outstanding 4,000; overdue outstanding 0 | PASS |
| T04 | `X-1,Test,5000,1000,2` | OVERDUE | `OVERDUE: 1`; overdue outstanding 4,000 | PASS |
| T05 | `X-1,Test,5000,6000,0` | Reject file with useful error | `ERROR: Invalid invoice data in CSV row 2: Paid amount cannot be bigger than total amount`; exit code 1; no JSON written | PASS |
| T06 | `X-1,Test,5000,0,0` and `X-2,Test,abc,0,0` | Reject file with row context | `ERROR: Invalid invoice data in CSV row 3: invalid literal for int() with base 10: 'abc'`; exit code 1; no JSON written | PASS |
| T07 | Input CSV does not exist | Clear error, no misleading report | `ERROR: CSV input file was not found: data/invoices.csv`; exit code 1; no JSON written | PASS |
| T08 duplicate | `X-1,Test,100,0,0` and `X-1,Other,200,0,0` | Reject duplicate ID | `ERROR: Invalid invoice data in CSV row 3: Duplicate invoice ID`; exit code 1 | PASS |
| T08 missing header | Header without `days_overdue` | Reject missing header | `ERROR: Missing CSV column: days_overdue`; exit code 1 | PASS |
| T09 | Header only, no data rows | Zero totals and zero counts | Count 0; all totals 0; all status counts 0; exit code 0 | PASS |

## Extra checks
- Completely empty CSV file: `ERROR: CSV file is empty (no header row)`, exit code 1.
- Blank invoice ID (spaces only): rejected with `Invoice ID cannot be empty`, exit code 1.

## Notes
- T03 is UNPAID because the balance is not zero and overdue days are zero.
- On every error the program prints "No new report was generated." The JSON file is written only after all rows are validated, so an old `outputs/summary.json` is never presented as a new result.
