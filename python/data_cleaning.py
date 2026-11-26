"""Clean a retail sales CSV without changing its original source file."""

import argparse
import re
import sys
from pathlib import Path
from typing import Optional

import pandas as pd

from data_quality import (
    PROJECT_ROOT,
    choose_date_column,
    create_quality_report,
    find_date_columns,
    resolve_input_path,
    standardize_column_names,
    read_csv,
    write_quality_report,
)


NUMERIC_NAME_HINTS = (
    "sales",
    "revenue",
    "amount",
    "quantity",
    "qty",
    "price",
    "cost",
    "profit",
    "discount",
)


def clean_dataframe(data: pd.DataFrame) -> tuple:
    """Return a cleaned copy and a short summary of the transformations."""
    cleaned = data.copy()
    cleaned.columns = standardize_column_names(cleaned.columns)

    # Trim text so whitespace does not split otherwise identical labels or values.
    text_columns = cleaned.select_dtypes(include=["object", "string"]).columns
    for column in text_columns:
        cleaned[column] = cleaned[column].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )

    duplicates_removed = int(cleaned.duplicated().sum())
    cleaned = cleaned.drop_duplicates().copy()

    converted_dates = []
    for column in find_date_columns(cleaned.columns):
        cleaned[column] = pd.to_datetime(cleaned[column], errors="coerce")
        converted_dates.append(column)

    converted_numeric = []
    for column in cleaned.columns:
        name = re.sub(r"_+", "_", str(column).lower())
        if any(hint in name for hint in NUMERIC_NAME_HINTS):
            cleaned[column] = pd.to_numeric(cleaned[column], errors="coerce")
            converted_numeric.append(column)

    summary = {
        "duplicates_removed": duplicates_removed,
        "date_columns_converted": converted_dates,
        "numeric_columns_converted": converted_numeric,
        "date_column_selected": choose_date_column(cleaned.columns),
    }
    return cleaned, summary


def clean_dataset(
    input_path: Optional[str] = None,
    output_path: Optional[str] = None,
    quality_report_path: Optional[str] = None,
) -> pd.DataFrame:
    """Clean one CSV, export the result, and write its source quality report."""
    source = resolve_input_path(input_path)
    original = read_csv(source)
    destination = (
        Path(output_path).expanduser()
        if output_path
        else PROJECT_ROOT / "dataset" / "cleaned_sales.csv"
    )
    if not destination.is_absolute():
        destination = PROJECT_ROOT / destination
    destination = destination.resolve()
    if source.resolve() == destination:
        raise ValueError("The output path must differ from the original source CSV.")

    cleaned, summary = clean_dataframe(original)
    destination.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(destination, index=False)

    report = create_quality_report(original, str(source))
    report += (
        "\nCleaning run summary:\n"
        f"- Rows written: {len(cleaned):,}\n"
        f"- Duplicate rows removed: {summary['duplicates_removed']:,}\n"
        f"- Date columns converted: "
        f"{', '.join(summary['date_columns_converted']) or 'none identified'}\n"
        f"- Numeric columns converted: "
        f"{', '.join(summary['numeric_columns_converted']) or 'none identified'}\n"
        "- Invalid dates and unparseable numeric values are represented as missing "
        "values in the cleaned file.\n"
    )
    report_destination = (
        Path(quality_report_path).expanduser()
        if quality_report_path
        else PROJECT_ROOT / "reports" / "data_quality_report.txt"
    )
    if not report_destination.is_absolute():
        report_destination = PROJECT_ROOT / report_destination
    write_quality_report(report, report_destination.resolve())

    print(f"Source: {source}")
    print(f"Original shape: {original.shape}")
    print(f"Cleaned shape: {cleaned.shape}")
    print(f"Cleaned CSV saved to: {destination}")
    print(f"Quality report saved to: {report_destination.resolve()}")
    return cleaned


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        help="Source CSV path, relative to the project folder or absolute.",
    )
    parser.add_argument(
        "--output",
        help="Cleaned CSV path (default: dataset/cleaned_sales.csv).",
    )
    parser.add_argument(
        "--report",
        help="Quality report path (default: reports/data_quality_report.txt).",
    )
    args = parser.parse_args()
    try:
        clean_dataset(args.input, args.output, args.report)
    except (FileNotFoundError, ValueError) as error:
        print(f"Data cleaning failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
