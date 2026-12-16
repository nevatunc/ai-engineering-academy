import json
from pathlib import Path

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = ["invoice_id", "customer", "total_mkd", "paid_mkd", "overdue_days"]
NUMERIC_COLUMNS = ["total_mkd", "paid_mkd", "overdue_days"]
STATUSES = ["PAID", "OVERDUE", "UNPAID"]


def read_raw(path):
    raw = pd.read_csv(path, dtype=str, keep_default_na=False, na_values=[""])
    missing = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        raise ValueError(f"missing required columns: {', '.join(missing)}")
    raw.insert(0, "source_row", np.arange(2, len(raw) + 2))
    return raw


def load_and_validate(path):
    raw = read_raw(path)
    data = raw.copy()
    data["invoice_id"] = data["invoice_id"].str.strip()
    data["customer"] = data["customer"].str.strip()

    checks = {}
    checks["missing invoice_id"] = data["invoice_id"].isna() | (data["invoice_id"] == "")
    checks["missing customer"] = data["customer"].isna() | (data["customer"] == "")

    numbers = {}
    for column in NUMERIC_COLUMNS:
        text = data[column].str.strip()
        numbers[column] = pd.to_numeric(text, errors="coerce")
        checks[f"missing {column}"] = text.isna()
        checks[f"invalid numeric {column}"] = text.notna() & numbers[column].isna()
        checks[f"non-integer {column}"] = numbers[column].notna() & (numbers[column] % 1 != 0)
        checks[f"negative {column}"] = numbers[column] < 0

    checks["paid_mkd greater than total_mkd"] = numbers["paid_mkd"] > numbers["total_mkd"]
    checks["duplicate invoice_id"] = data["invoice_id"].notna() & data.duplicated(subset="invoice_id", keep="first")

    flags = pd.DataFrame(checks)
    reasons = flags.apply(lambda row: "; ".join(row.index[row]), axis=1)
    rejected_mask = reasons != ""

    valid = data.loc[~rejected_mask, ["source_row", "invoice_id", "customer"]].copy()
    for column in NUMERIC_COLUMNS:
        valid[column] = numbers[column][~rejected_mask].astype("int64")
    valid["invoice_id"] = valid["invoice_id"].astype(object)
    valid["customer"] = valid["customer"].astype(object)
    valid = valid[REQUIRED_COLUMNS + ["source_row"]].reset_index(drop=True)

    rejected = raw.loc[rejected_mask].copy()
    rejected["reason"] = reasons[rejected_mask]
    rejected = rejected.reset_index(drop=True)
    return valid, rejected, len(raw)


def add_derived_columns(valid):
    result = valid.copy()
    result["outstanding_mkd"] = result["total_mkd"] - result["paid_mkd"]
    result["status"] = np.where(
        result["outstanding_mkd"] == 0,
        "PAID",
        np.where(result["overdue_days"] > 0, "OVERDUE", "UNPAID"),
    )
    return result


def quality_report(raw_count, valid, rejected):
    reasons = rejected["reason"] if len(rejected) else pd.Series([], dtype=str)
    return {
        "raw_rows": int(raw_count),
        "valid_records": int(len(valid)),
        "rejected_rows": int(len(rejected)),
        "duplicate_ids": int(reasons.str.contains("duplicate invoice_id").sum()),
        "missing_total": int(reasons.str.contains("missing total_mkd").sum()),
        "overpaid_invoices": int(reasons.str.contains("paid_mkd greater than total_mkd").sum()),
        "invalid_numeric_total": int(reasons.str.contains("invalid numeric total_mkd").sum()),
    }


def summarize_invoices(valid):
    if len(valid) == 0:
        return {
            "invoice_count": 0,
            "total_invoiced_mkd": 0,
            "total_paid_mkd": 0,
            "total_outstanding_mkd": 0,
            "overdue_outstanding_mkd": 0,
            "status_counts": {name: 0 for name in STATUSES},
            "average_outstanding_mkd": None,
            "median_outstanding_mkd": None,
            "overdue_invoice_ids": [],
            "top_outstanding": [],
            "by_status": [],
            "by_customer": [],
        }

    df = add_derived_columns(valid)
    overdue = df[df["status"] == "OVERDUE"]
    ranked = df.sort_values(["outstanding_mkd", "invoice_id"], ascending=[False, True])
    counts = df["status"].value_counts()

    by_status = (
        df.groupby("status")
        .agg(invoice_count=("invoice_id", "size"), outstanding_mkd=("outstanding_mkd", "sum"))
        .reset_index()
        .sort_values(["outstanding_mkd", "status"], ascending=[False, True])
    )
    by_customer = (
        df.groupby("customer")
        .agg(invoice_count=("invoice_id", "size"), outstanding_mkd=("outstanding_mkd", "sum"))
        .reset_index()
        .sort_values(["outstanding_mkd", "customer"], ascending=[False, True])
    )

    return {
        "invoice_count": int(len(df)),
        "total_invoiced_mkd": int(df["total_mkd"].sum()),
        "total_paid_mkd": int(df["paid_mkd"].sum()),
        "total_outstanding_mkd": int(df["outstanding_mkd"].sum()),
        "overdue_outstanding_mkd": int(overdue["outstanding_mkd"].sum()),
        "status_counts": {name: int(counts.get(name, 0)) for name in STATUSES},
        "average_outstanding_mkd": round(float(df["outstanding_mkd"].mean()), 2),
        "median_outstanding_mkd": float(df["outstanding_mkd"].median()),
        "overdue_invoice_ids": sorted(overdue["invoice_id"].tolist()),
        "top_outstanding": [
            {"invoice_id": str(r.invoice_id), "outstanding_mkd": int(r.outstanding_mkd)}
            for r in ranked.head(3).itertuples()
        ],
        "by_status": json.loads(by_status.to_json(orient="records")),
        "by_customer": json.loads(by_customer.to_json(orient="records")),
    }


def write_reports(valid, rejected, summary, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    add_derived_columns(valid).to_csv(folder / "validated_invoices.csv", index=False)
    rejected.to_csv(folder / "rejected_rows.csv", index=False)
    with open(folder / "portfolio_summary.json", "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=2)
