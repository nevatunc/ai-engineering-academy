

| Test | Dataset change | Expected result | Observed result | Status |
|---|---|---|---|---|
| T1 | Original six invoices | Totals and statuses match the baseline | 6 valid, 0 invalid; invoiced 61,000; received 26,000; outstanding 37,000; overpayment 2,000 | PASS |
| T2 | `invoices = []` | Zero totals and no crash | No invoices message; all counts and totals stay at zero | PASS |
| T3 | Add `{"id": "INV-107", "total": 0, "paid": 0, "days_overdue": 0}` | INVALID and excluded from totals | Record printed as INVALID; totals do not include it | PASS |
| T4 | Add `{"id": "INV-108", "total": 1000, "paid": -50, "days_overdue": 0}` | INVALID and excluded from totals | Record printed as INVALID; totals do not include it | PASS |
| T5 | Add `{"id": "INV-109", "total": 1000, "paid": 1000, "days_overdue": 5}` | PAID wins over OVERDUE | Status is PAID because this rule is checked first | PASS |
| T6 | Add `{"id": "INV-110", "total": 1000, "paid": 300, "days_overdue": 2}` | OVERDUE and outstanding greater than zero | Status is OVERDUE; outstanding is 700 MKD | PASS |
| T7 | Add `{"id": "INV-111", "total": 1000, "paid": 1200, "days_overdue": 4}` | OVERPAID wins over OVERDUE | Status is OVERPAID; overpayment is 200 MKD | PASS |
| T8 | Add a blank ID or remove a required key | INVALID; remaining records still processed | Invalid record is skipped with `continue`; other invoices are processed | PASS |
