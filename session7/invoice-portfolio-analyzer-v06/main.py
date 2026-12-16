from models import Invoice, InvoicePortfolio
from pandas_pipeline import add_derived_columns, load_and_validate, quality_report, summarize_invoices, write_reports

INPUT_PATH = "data/invoices_raw.csv"
REPORTS_FOLDER = "reports"


def build_portfolio(valid):
    portfolio = InvoicePortfolio()
    for row in valid.itertuples():
        portfolio.add_invoice(
            Invoice(row.invoice_id, row.customer, int(row.total_mkd), int(row.paid_mkd), int(row.overdue_days))
        )
    return portfolio


def main():
    try:
        valid, rejected, raw_count = load_and_validate(INPUT_PATH)
    except (ValueError, FileNotFoundError) as error:
        print(f"Error: {error}")
        return

    quality = quality_report(raw_count, valid, rejected)
    summary = summarize_invoices(valid)
    summary = {"data_quality": quality, **summary}

    print("Data quality")
    for key, value in quality.items():
        print(f"  {key}: {value}")

    print("\nRejected rows")
    for row in rejected.itertuples():
        print(f"  line {row.source_row}: {row.invoice_id} -> {row.reason}")

    print("\nValidated invoices")
    print(add_derived_columns(valid).drop(columns="source_row").to_string(index=False))

    print("\nPortfolio summary")
    for key in ["invoice_count", "total_invoiced_mkd", "total_paid_mkd", "total_outstanding_mkd",
                "overdue_outstanding_mkd", "status_counts", "average_outstanding_mkd",
                "median_outstanding_mkd", "overdue_invoice_ids", "top_outstanding"]:
        print(f"  {key}: {summary[key]}")

    portfolio = build_portfolio(valid)
    same = (
        portfolio.total_invoiced == summary["total_invoiced_mkd"]
        and portfolio.total_paid == summary["total_paid_mkd"]
        and portfolio.total_outstanding == summary["total_outstanding_mkd"]
        and portfolio.overdue_outstanding == summary["overdue_outstanding_mkd"]
        and portfolio.status_counts == summary["status_counts"]
    )
    print(f"\nMatches v0.5 object model: {same}")

    write_reports(valid, rejected, summary, REPORTS_FOLDER)
    print(f"Reports saved to {REPORTS_FOLDER}/")


if __name__ == "__main__":
    main()
