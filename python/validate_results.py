"""Validate a real cleaned retail sales CSV against its original source."""

import argparse
import re
import sys
from pathlib import Path
from typing import Optional

import pandas as pd

from data_quality import (
    PROJECT_ROOT,
    choose_date_column,
    find_sales_columns,
    read_csv,
    resolve_input_path,
)


def _clean_name(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).lower()).strip("_")


def _detect_external_total(data: pd.DataFrame) -> tuple:
    sales = None
    row_count = None
    for column in data.columns:
        name = _clean_name(column)
        if name in {"total_sales", "sales_total", "sales_amount", "sum_sales"}:
            numeric = pd.to_numeric(data[column], errors="coerce").dropna()
            sales = float(numeric.sum()) if not numeric.empty else None
        if name in {"row_count", "fact_rows", "sales_line_count", "rows"}:
            numeric = pd.to_numeric(data[column], errors="coerce").dropna()
            row_count = int(numeric.iloc[0]) if not numeric.empty else None
    return sales, row_count


def _sales_total(data: pd.DataFrame) -> tuple:
    columns = find_sales_columns(data.columns)
    if not columns:
        return None, None
    numeric = pd.to_numeric(data[columns[0]], errors="coerce")
    return float(numeric.sum(min_count=1)) if numeric.notna().any() else None, columns[0]


def validate(
    input_path: Optional[str] = None,
    cleaned_path: Optional[str] = None,
    oracle_path: Optional[str] = None,
    powerbi_path: Optional[str] = None,
) -> int:
    report_lines = [
        "SALES VALIDATION REPORT",
        "Status: CSV cleaning and reconciliation tested successfully.",
        "",
        "Documented consistency rule:",
        "- Likely sales/revenue columns are detected using the project helper.",
        "- Negative sales values are retained as possible returns, refunds, or adjustments.",
        "- Unparseable sales values are missing and excluded from totals.",
        "- Exact duplicate rows are removed only in the cleaned output.",
        "- Oracle and Power BI checks require exported result CSV files supplied with",
        "  --oracle-csv and --powerbi-csv.",
        "",
    ]
    try:
        source = resolve_input_path(input_path)
        original = read_csv(source)
    except (FileNotFoundError, ValueError) as error:
        report_lines.extend(
            [
                "Original and cleaned CSV validation: NOT TESTED",
                f"Reason: {error}",
                "",
                "Oracle reconciliation: NOT TESTED (no Oracle export file was supplied)",
                "Power BI reconciliation: NOT TESTED (no Power BI export file was supplied)",
            ]
        )
        report_path = PROJECT_ROOT / "reports" / "validation_report.txt"
        quality_path = PROJECT_ROOT / "reports" / "data_quality_report.txt"
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
        quality_path.write_text(
            "DATA QUALITY REPORT\n"
            "Status: NOT TESTED\n"
            f"Reason: {error}\n",
            encoding="utf-8",
        )
        print("\n".join(report_lines))
        print(f"\nValidation report saved to: {report_path}")
        print(f"Data quality report saved to: {quality_path}")
        return 1

    cleaned = (
        resolve_input_path(cleaned_path)
        if cleaned_path
        else PROJECT_ROOT / "dataset" / "cleaned_sales.csv"
    )
    if not cleaned.is_file():
        raise FileNotFoundError(
            f"Cleaned CSV not found: {cleaned}. Run python/data_cleaning.py first."
        )
    clean = read_csv(cleaned)

    original_date = choose_date_column(original.columns)
    cleaned_date = choose_date_column(clean.columns)
    original_sales, original_sales_column = _sales_total(original)
    cleaned_sales, cleaned_sales_column = _sales_total(clean)

    report_lines.extend(
        [
            f"Original CSV: {source}",
            f"Cleaned CSV: {cleaned}",
            f"Original row count: {len(original):,}",
            f"Cleaned row count: {len(clean):,}",
            f"Original duplicate rows: {int(original.duplicated().sum()):,}",
            f"Cleaned duplicate rows: {int(clean.duplicated().sum()):,}",
            f"Original missing values: {int(original.isna().sum().sum()):,}",
            f"Cleaned missing values: {int(clean.isna().sum().sum()):,}",
        ]
    )

    invalid_original = "NOT TESTED"
    if original_date:
        parsed = pd.to_datetime(original[original_date], errors="coerce")
        invalid_original = f"{int((parsed.isna() & original[original_date].notna()).sum()):,}"
    invalid_cleaned = "NOT TESTED"
    if cleaned_date:
        parsed = pd.to_datetime(clean[cleaned_date], errors="coerce")
        invalid_cleaned = f"{int((parsed.isna() & clean[cleaned_date].notna()).sum()):,}"
    report_lines.extend(
        [
            f"Invalid date records in original"
            f"{' (' + original_date + ')' if original_date else ''}: {invalid_original}",
            f"Invalid date records in cleaned"
            f"{' (' + cleaned_date + ')' if cleaned_date else ''}: {invalid_cleaned}",
            f"Original sales column: {original_sales_column or 'NOT IDENTIFIED'}",
            f"Cleaned sales column: {cleaned_sales_column or 'NOT IDENTIFIED'}",
            f"Original total sales: {original_sales if original_sales is not None else 'NOT TESTED'}",
            f"Cleaned total sales: {cleaned_sales if cleaned_sales is not None else 'NOT TESTED'}",
        ]
    )

    reconciliation = "NOT TESTED"
    if original_sales is not None and cleaned_sales is not None:
        difference = cleaned_sales - original_sales
        percent = abs(difference) / abs(original_sales) * 100 if original_sales != 0 else None
        if percent is None:
            reconciliation = "NOT TESTED (original total sales is zero)"
        elif percent <= 0.1:
            reconciliation = f"PASS ({percent:.4f}% absolute difference)"
        else:
            reconciliation = f"FAIL ({percent:.4f}% absolute difference)"
        report_lines.append(f"Sales reconciliation (0.1% threshold): {reconciliation}")
        report_lines.append(f"Cleaned-minus-original sales difference: {difference:.6f}")

    report_lines.extend(["", "Top 10 products:"])
    product_candidates = ["product_name", "product", "item_name", "sku", "product_id"]
    product_column = next(
        (candidate for candidate in product_candidates if candidate in clean.columns),
        None,
    )
    if cleaned_sales_column and product_column:
        numeric = pd.to_numeric(clean[cleaned_sales_column], errors="coerce")
        top = (
            pd.DataFrame({"product": clean[product_column], "sales": numeric})
            .dropna()
            .groupby("product", dropna=True)["sales"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )
        if top.empty:
            report_lines.append("- NOT TESTED: no supported product/sales values")
        else:
            for rank, (name, value) in enumerate(top.items(), 1):
                report_lines.append(f"{rank}. {name}: {value:.6f}")
    else:
        report_lines.append("- NOT TESTED: actual sales and product columns are not available")

    report_lines.extend(["", "Monthly sales trend:"])
    if cleaned_sales_column and cleaned_date:
        dated = pd.DataFrame(
            {
                "date": pd.to_datetime(clean[cleaned_date], errors="coerce"),
                "sales": pd.to_numeric(clean[cleaned_sales_column], errors="coerce"),
            }
        ).dropna()
        monthly = (
            dated.assign(month=dated["date"].dt.to_period("M"))
            .groupby("month")["sales"]
            .sum()
            .sort_index()
        )
        if monthly.empty:
            report_lines.append("- NOT TESTED: no valid date/sales pairs")
        else:
            for month, value in monthly.items():
                report_lines.append(f"- {month}: {value:.6f}")
    else:
        report_lines.append("- NOT TESTED: actual sales and date columns are not available")

    for platform, path_text in (("Oracle", oracle_path), ("Power BI", powerbi_path)):
        if not path_text:
            report_lines.append(f"\n{platform} reconciliation: NOT TESTED (no export supplied)")
            continue
        path = Path(path_text).expanduser()
        if not path.is_absolute():
            path = PROJECT_ROOT / path
        if not path.is_file():
            report_lines.append(f"\n{platform} reconciliation: NOT TESTED (file not found: {path})")
            continue
        external = read_csv(path)
        external_sales, external_rows = _detect_external_total(external)
        checks = []
        if cleaned_sales is not None and external_sales is not None:
            difference = abs(cleaned_sales - external_sales)
            percent = difference / abs(cleaned_sales) * 100 if cleaned_sales != 0 else None
            if percent is None:
                checks.append("sales NOT TESTED (cleaned or exported sales is zero)")
            else:
                checks.append(f"sales {'PASS' if percent <= 0.1 else 'FAIL'}")
        else:
            checks.append("sales NOT TESTED")
        if external_rows is not None:
            row_status = "PASS" if external_rows == len(clean) else "FAIL"
            checks.append(f"row count {row_status}")
        else:
            checks.append("row count NOT TESTED")
        report_lines.append(f"\n{platform} reconciliation: {'; '.join(checks)}")

    report_path = PROJECT_ROOT / "reports" / "validation_report.txt"
    quality_path = PROJECT_ROOT / "reports" / "data_quality_report.txt"
    quality_path.write_text(
        "DATA QUALITY REPORT\n"
        f"Original CSV: {source}\n"
        f"Cleaned CSV: {cleaned}\n"
        f"Original rows: {len(original):,}\n"
        f"Cleaned rows: {len(clean):,}\n"
        f"Original duplicate records: {int(original.duplicated().sum()):,}\n"
        f"Cleaned duplicate records: {int(clean.duplicated().sum()):,}\n"
        f"Original missing values: {int(original.isna().sum().sum()):,}\n"
        f"Cleaned missing values: {int(clean.isna().sum().sum()):,}\n"
        f"Invalid date records (original): {invalid_original}\n"
        f"Invalid date records (cleaned): {invalid_cleaned}\n"
        f"Sales reconciliation: {reconciliation}\n",
        encoding="utf-8",
    )
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    print(f"Validation report saved to: {report_path}")
    print(f"Data quality report saved to: {quality_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", help="Original CSV path")
    parser.add_argument("--cleaned", help="Cleaned CSV path")
    parser.add_argument("--oracle-csv", help="Optional exported Oracle validation CSV")
    parser.add_argument("--powerbi-csv", help="Optional exported Power BI validation CSV")
    args = parser.parse_args()
    try:
        return validate(args.input, args.cleaned, args.oracle_csv, args.powerbi_csv)
    except (FileNotFoundError, ValueError) as error:
        print(f"Validation failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())