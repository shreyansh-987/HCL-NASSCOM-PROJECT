"""Helpers for checking retail sales CSV data quality."""

import argparse
import re
import sys
from pathlib import Path
from typing import Optional, Sequence

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATE_NAME_HINTS = ("date", "datetime", "timestamp")
DATE_PREFERRED_NAMES = (
    "order_date",
    "transaction_date",
    "invoice_date",
    "purchase_date",
    "date",
)


def standardize_column_name(name: object) -> str:
    """Convert a column label to lowercase snake_case."""
    value = str(name).strip().lower()
    value = re.sub(r"[^\w]+", "_", value)
    return re.sub(r"_+", "_", value).strip("_")


def standardize_column_names(columns: Sequence[object]) -> list:
    """Standardize labels and make duplicate standardized names unique."""
    standardized = []
    counts = {}
    for column in columns:
        base = standardize_column_name(column) or "unnamed_column"
        counts[base] = counts.get(base, 0) + 1
        standardized.append(base if counts[base] == 1 else f"{base}_{counts[base]}")
    return standardized


def find_date_columns(columns: Sequence[object]) -> list:
    """Find columns whose names indicate that they contain dates or timestamps."""
    return [
        column
        for column in columns
        if any(hint in standardize_column_name(column) for hint in DATE_NAME_HINTS)
    ]


def choose_date_column(columns: Sequence[object]) -> Optional[str]:
    """Choose the most likely transaction date column, if one is available."""
    normalized = {standardize_column_name(column): column for column in columns}
    for candidate in DATE_PREFERRED_NAMES:
        if candidate in normalized:
            return normalized[candidate]

    candidates = find_date_columns(columns)
    return candidates[0] if candidates else None


def find_sales_columns(columns: Sequence[object]) -> list:
    """Return likely sales/revenue columns while avoiding quantity and unit price."""
    exact_names = {
        "sales",
        "total_sales",
        "sales_amount",
        "revenue",
        "total_revenue",
        "amount",
        "total_amount",
        "net_sales",
        "line_total",
        "subtotal",
    }
    matches = []
    for column in columns:
        name = standardize_column_name(column)
        has_sales_measure_suffix = name.endswith(
            ("_sales", "_revenue", "_amount", "_turnover")
        )
        if name in exact_names or has_sales_measure_suffix:
            matches.append(column)
    return matches


def resolve_input_path(
    requested_path: Optional[str],
    project_root: Path = PROJECT_ROOT,
    prefer_cleaned: bool = False,
) -> Path:
    """Resolve an explicit path or a single CSV in dataset/."""
    if requested_path:
        path = Path(requested_path).expanduser()
        return path.resolve() if path.is_absolute() else (project_root / path).resolve()

    cleaned = project_root / "dataset" / "cleaned_sales.csv"
    if prefer_cleaned and cleaned.is_file():
        return cleaned.resolve()

    dataset_dir = project_root / "dataset"
    candidates = sorted(
        path.resolve()
        for path in dataset_dir.glob("*.csv")
        if path.name.lower() != "cleaned_sales.csv"
    )
    if len(candidates) == 1:
        return candidates[0]
    if len(candidates) > 1:
        names = ", ".join(path.name for path in candidates)
        raise ValueError(
            f"More than one source CSV was found in {dataset_dir}: {names}. "
            "Pass the intended file with --input."
        )
    raise FileNotFoundError(
        f"No source CSV was found in {dataset_dir}. Download a retail sales CSV "
        "from Kaggle, place it in dataset/, and pass its filename with --input."
    )


def read_csv(path: Path) -> pd.DataFrame:
    """Read a CSV and provide a clear error for common file/encoding problems."""
    if not path.is_file():
        raise FileNotFoundError(f"CSV file not found: {path}")
    try:
        return pd.read_csv(path, encoding="utf-8-sig")
    except UnicodeDecodeError as error:
        raise ValueError(
            f"Could not decode {path} as UTF-8. Re-save the CSV as UTF-8 and try again."
        ) from error
    except pd.errors.ParserError as error:
        raise ValueError(f"Could not parse CSV file {path}: {error}") from error


def create_quality_report(data: pd.DataFrame, source_name: str) -> str:
    """Build a plain-text report from observed values; do not infer business meaning."""
    lines = [
        "SALES DATA QUALITY REPORT",
        f"Source file: {source_name}",
        f"Rows: {len(data):,}",
        f"Columns: {len(data.columns):,}",
        "",
        "Column names and data types:",
    ]
    for column, dtype in data.dtypes.items():
        lines.append(f"- {column}: {dtype}")

    lines.extend(["", "Missing values by column:"])
    missing = data.isna().sum()
    if missing.sum() == 0:
        lines.append("- None found")
    else:
        lines.extend(
            f"- {column}: {count:,}"
            for column, count in missing.items()
            if count > 0
        )

    lines.extend(
        [
            "",
            f"Exact duplicate rows: {int(data.duplicated().sum()):,}",
            "",
            "Invalid date values:",
        ]
    )
    date_columns = find_date_columns(data.columns)
    if not date_columns:
        lines.append("- No date-like column was identified by its name")
    else:
        for column in date_columns:
            parsed = pd.to_datetime(data[column], errors="coerce")
            invalid_count = int((parsed.isna() & data[column].notna()).sum())
            lines.append(f"- {column}: {invalid_count:,}")

    lines.extend(["", "Negative values in likely sales columns:"])
    sales_columns = find_sales_columns(data.columns)
    if not sales_columns:
        lines.append("- No likely sales/revenue column was identified")
    else:
        for column in sales_columns:
            numeric = pd.to_numeric(data[column], errors="coerce")
            negative_count = int((numeric < 0).sum())
            lines.append(
                f"- {column}: {negative_count:,} negative value(s); "
                "review as possible returns, adjustments, or data errors"
            )

    lines.extend(
        [
            "",
            "Cleaning decisions used by data_cleaning.py:",
            "- Column names are normalized to lowercase snake_case.",
            "- Leading/trailing whitespace is removed from text values.",
            "- Rows identical after column-name normalization and text trimming "
            "are removed from the cleaned output.",
            "- Recognized date columns are parsed; invalid entries become missing values.",
            "- Likely numeric sales, quantity, price, cost, profit, and discount fields "
            "are converted to numbers; unparseable entries become missing values.",
            "- Missing values and negative sales values are reported, not silently "
            "imputed or deleted. Negative sales may represent returns.",
            "- The source CSV is never modified.",
        ]
    )
    return "\n".join(lines) + "\n"


def write_quality_report(report: str, output_path: Path) -> Path:
    """Write a report, creating its parent directory when needed."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    return output_path


def run_data_quality(
    input_path: Optional[str] = None,
    report_path: Optional[str] = None,
) -> Path:
    """Load a source CSV and write a data quality report."""
    source = resolve_input_path(input_path)
    data = read_csv(source)
    destination = (
        Path(report_path).expanduser()
        if report_path
        else PROJECT_ROOT / "reports" / "data_quality_report.txt"
    )
    if not destination.is_absolute():
        destination = PROJECT_ROOT / destination
    saved_report = write_quality_report(
        create_quality_report(data, str(source)), destination.resolve()
    )
    print(f"Quality report saved to: {saved_report}")
    return saved_report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        help="Source CSV path, relative to the project folder or absolute.",
    )
    parser.add_argument(
        "--report",
        help="Output report path (default: reports/data_quality_report.txt).",
    )
    args = parser.parse_args()
    try:
        run_data_quality(args.input, args.report)
    except (FileNotFoundError, ValueError) as error:
        print(f"Data quality check failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
