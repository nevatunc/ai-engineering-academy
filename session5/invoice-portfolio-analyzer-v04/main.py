from file_io import export_summary, load_portfolio

INPUT_PATH = "data/invoices.csv"
OUTPUT_PATH = "outputs/summary.json"


def print_summary(title, portfolio):
    print(title)
    print(f"  Invoice count:       {portfolio.invoice_count}")
    print(f"  Total invoiced:      {portfolio.total_invoiced:,} MKD")
    print(f"  Total paid:          {portfolio.total_paid:,} MKD")
    print(f"  Total outstanding:   {portfolio.total_outstanding:,} MKD")
    print(f"  Overdue outstanding: {portfolio.overdue_outstanding:,} MKD")
    print(f"  Status counts:       {portfolio.status_counts}")


def main():
    try:
        portfolio = load_portfolio(INPUT_PATH)
    except ValueError as error:
        print(f"Error: {error}")
        return

    print_summary("Summary before payment", portfolio)

    invoice = portfolio.get_invoice("INV-102")
    print(f"\n{invoice.invoice_id}: balance={invoice.balance}, status={invoice.status}")

    invoice.apply_payment(5000)
    print(f"{invoice.invoice_id} after payment: balance={invoice.balance}, status={invoice.status}\n")

    print_summary("Summary after payment", portfolio)

    try:
        invoice.apply_payment(1)
    except ValueError as error:
        print(f"\nSecond payment rejected: {error}")

    try:
        export_summary(portfolio, OUTPUT_PATH)
        print(f"\nSummary saved to {OUTPUT_PATH}")
    except ValueError as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
