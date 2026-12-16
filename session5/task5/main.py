import sys
from pathlib import Path

from file_io import load_portfolio, save_report

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "invoices.csv"
OUTPUT_FILE = BASE_DIR / "outputs" / "summary.json"


def main():
    try:
        portfolio = load_portfolio(INPUT_FILE)
        portfolio.apply_payment("INV-102", 5000)
        save_report(portfolio, OUTPUT_FILE)
    except (FileNotFoundError, ValueError) as error:
        print(f"ERROR: {error}")
        print("No new report was generated.")
        return 1
    report = portfolio.to_report()
    print("Invoice Portfolio Analyzer v0.4")
    print("Invoice count:", report["invoice_count"])
    print("Total invoiced:", report["total_invoiced_mkd"], "MKD")
    print("Total paid:", report["total_paid_mkd"], "MKD")
    print("Total outstanding:", report["total_outstanding_mkd"], "MKD")
    print("Overdue outstanding:", report["overdue_outstanding_mkd"], "MKD")
    print("Status counts:", report["status_counts"])
    print("JSON report saved to", OUTPUT_FILE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
