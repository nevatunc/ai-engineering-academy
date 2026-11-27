# main.py

import sys

from invoice_rules import summarize_invoices
from file_io import load_invoices, save_report

INPUT_FILE = "data/invoices.csv"
OUTPUT_FILE = "outputs/summary.json"


def main():
    try:
        invoices = load_invoices(INPUT_FILE)
        report = summarize_invoices(invoices)
        save_report(report, OUTPUT_FILE)
    except FileNotFoundError:
        print("ERROR: CSV input file was not found:", INPUT_FILE)
        print("No new report was generated.")
        sys.exit(1)
    except ValueError as error:
        print("ERROR:", error)
        print("No new report was generated.")
        sys.exit(1)

    print("Invoice Portfolio Analyzer v0.3")
    print("Invoice count:", report["invoice_count"])
    print("Total invoiced:", report["total_invoiced_mkd"], "MKD")
    print("Total paid:", report["total_paid_mkd"], "MKD")
    print("Total outstanding:", report["total_outstanding_mkd"], "MKD")
    print("Overdue outstanding:", report["overdue_outstanding_mkd"], "MKD")
    print("Status counts:", report["status_counts"])
    print("JSON report saved to", OUTPUT_FILE)


if __name__ == "__main__":
    main()
