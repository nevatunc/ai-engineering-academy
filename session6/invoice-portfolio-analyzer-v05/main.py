from file_io import export_report, load_portfolio
from numpy_analytics import summarize_portfolio

INPUT_PATH = "data/invoices.csv"
OUTPUT_PATH = "outputs/report.json"


def print_report(title, report):
    print(title)
    print(f"  Invoice count:        {report['invoice_count']}")
    print(f"  Total invoiced:       {report['total_invoiced_mkd']:,} MKD")
    print(f"  Total paid:           {report['total_paid_mkd']:,} MKD")
    print(f"  Total outstanding:    {report['total_outstanding_mkd']:,} MKD")
    print(f"  Overdue outstanding:  {report['overdue_outstanding_mkd']:,} MKD")
    print(f"  Status counts:        {report['status_counts']}")
    print(f"  Average outstanding:  {report['average_outstanding_mkd']}")
    print(f"  Median outstanding:   {report['median_outstanding_mkd']}")
    print("  Overdue invoices:")
    for item in report["overdue_invoices"]:
        print(f"    {item['invoice_id']}  {item['customer']:<10} {item['balance_mkd']:>6,} MKD  {item['days_overdue']} days")
    print("  Ranking by outstanding:")
    for position, item in enumerate(report["ranked_invoices"], start=1):
        print(f"    {position}. {item['invoice_id']}  {item['balance_mkd']:,} MKD")


def main():
    try:
        portfolio = load_portfolio(INPUT_PATH)
    except ValueError as error:
        print(f"Error: {error}")
        return

    print_report("Report before payment", summarize_portfolio(portfolio.invoices))

    portfolio.apply_payment("INV-102", 5000)
    print("\nApplied 5,000 MKD payment to INV-102\n")

    report = summarize_portfolio(portfolio.invoices)
    print_report("Report after payment", report)

    try:
        export_report(report, OUTPUT_PATH)
        print(f"\nReport saved to {OUTPUT_PATH}")
    except ValueError as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
