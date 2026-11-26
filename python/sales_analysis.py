"""Analyze a cleaned retail sales CSV and create charts and factual insights."""

import argparse
import sys
from pathlib import Path
from typing import Optional

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from data_quality import (
    PROJECT_ROOT,
    choose_date_column,
    find_sales_columns,
    read_csv,
    resolve_input_path,
    standardize_column_name,
)


ORDER_NAME_CANDIDATES = (
    "order_id",
    "invoice_id",
    "transaction_id",
    "purchase_id",
    "receipt_id",
)
QUANTITY_NAME_CANDIDATES = ("quantity", "qty", "units_sold", "units")
PROFIT_NAME_CANDIDATES = ("profit", "total_profit", "gross_profit", "net_profit")
PRODUCT_NAME_CANDIDATES = (
    "product_name",
    "product",
    "item_name",
    "sku",
    "product_id",
)
CATEGORY_NAME_CANDIDATES = ("category", "product_category", "department")
REGION_NAME_CANDIDATES = (
    "region",
    "state",
    "city",
    "country",
    "territory",
    "location",
)


def find_column(columns, candidates):
    """Find a column by common name, then by a conservative partial match."""
    normalized = {standardize_column_name(column): column for column in columns}
    for candidate in candidates:
        if candidate in normalized:
            return normalized[candidate]
    for name, column in normalized.items():
        # product_category is a category field, not a product-name field.
        if "product" in candidates and name == "product_category":
            continue
        if any(candidate in name for candidate in candidates):
            return column
    return None


def detect_metrics(data: pd.DataFrame) -> dict:
    """Map available business metrics to columns actually present in the CSV."""
    sales_columns = find_sales_columns(data.columns)
    profit_column = find_column(data.columns, PROFIT_NAME_CANDIDATES)
    if profit_column and any(
        word in standardize_column_name(profit_column).split("_")
        for word in ("margin", "rate", "ratio", "percent", "percentage")
    ):
        profit_column = None
    return {
        "sales": sales_columns[0] if sales_columns else None,
        "order": find_column(data.columns, ORDER_NAME_CANDIDATES),
        "quantity": find_column(data.columns, QUANTITY_NAME_CANDIDATES),
        "profit": profit_column,
        "date": choose_date_column(data.columns),
        "product": find_column(data.columns, PRODUCT_NAME_CANDIDATES),
        "category": find_column(data.columns, CATEGORY_NAME_CANDIDATES),
        "region": find_column(data.columns, REGION_NAME_CANDIDATES),
    }


def _numeric_series(data: pd.DataFrame, column: str) -> pd.Series:
    return pd.to_numeric(data[column], errors="coerce")


def _grouped_sales(data: pd.DataFrame, group_column: str, sales_column: str):
    values = data[[group_column, sales_column]].copy()
    values[sales_column] = _numeric_series(data, sales_column)
    values = values.dropna(subset=[group_column, sales_column])
    return (
        values.groupby(group_column, dropna=True)[sales_column]
        .sum()
        .sort_values(ascending=False)
    )


def calculate_metrics(data: pd.DataFrame) -> dict:
    """Calculate supported totals and groupings from the detected columns."""
    columns = detect_metrics(data)
    results = {"columns": columns, "unsupported": []}
    sales_column = columns["sales"]

    if sales_column:
        sales = _numeric_series(data, sales_column)
        results["sales_values"] = sales.dropna()
        if not results["sales_values"].empty:
            results["total_sales"] = float(results["sales_values"].sum())
        else:
            results["unsupported"].append(
                "Total sales (the detected sales column has no numeric values)"
            )
    else:
        results["unsupported"].append("Sales totals and sales charts (no sales column)")
        results["sales_values"] = pd.Series(dtype=float)

    order_column = columns["order"]
    if order_column:
        results["total_orders"] = int(data[order_column].nunique(dropna=True))
    else:
        results["unsupported"].append("Total orders (no order/transaction ID column)")

    quantity_column = columns["quantity"]
    if quantity_column:
        quantity = _numeric_series(data, quantity_column).dropna()
        if not quantity.empty:
            results["total_quantity"] = float(quantity.sum())
        else:
            results["unsupported"].append(
                "Total quantity (the detected quantity column has no numeric values)"
            )
    else:
        results["unsupported"].append("Total quantity (no quantity column)")

    if "total_sales" in results and results.get("total_orders", 0) > 0:
        results["average_order_value"] = (
            results["total_sales"] / results["total_orders"]
        )
    else:
        missing_aov_parts = []
        if "total_sales" not in results:
            missing_aov_parts.append("numeric sales values")
        if "total_orders" not in results:
            missing_aov_parts.append("an order/transaction ID")
        elif results["total_orders"] == 0:
            missing_aov_parts.append("at least one non-missing order ID")
        results["unsupported"].append(
            "Average order value (requires " + " and ".join(missing_aov_parts) + ")"
        )

    profit_column = columns["profit"]
    if profit_column:
        profit = _numeric_series(data, profit_column).dropna()
        if not profit.empty:
            results["total_profit"] = float(profit.sum())
        else:
            results["unsupported"].append(
                "Total profit (the detected profit column has no numeric values)"
            )
    else:
        results["unsupported"].append("Total profit (no profit column)")

    if sales_column:
        for metric, field in (
            ("product_sales", "product"),
            ("regional_sales", "region"),
            ("category_sales", "category"),
        ):
            group_column = columns[field]
            if group_column:
                results[metric] = _grouped_sales(data, group_column, sales_column)

    date_column = columns["date"]
    if sales_column and date_column:
        dated = pd.DataFrame(
            {
                "date": pd.to_datetime(data[date_column], errors="coerce"),
                "sales": _numeric_series(data, sales_column),
            }
        ).dropna()
        if not dated.empty:
            results["monthly_sales"] = (
                dated.assign(month=dated["date"].dt.to_period("M"))
                .groupby("month")["sales"]
                .sum()
                .sort_index()
            )

    return results


def create_charts(results: dict, chart_dir: Path) -> list:
    """Save charts for the measures supported by the loaded data."""
    chart_dir.mkdir(parents=True, exist_ok=True)
    # Remove stale supported/unsupported chart outputs before regenerating them.
    for stale in chart_dir.glob("*.png"):
        stale.unlink()
    sns.set_theme(style="whitegrid")
    saved = []

    chart_specs = (
        ("monthly_sales", "Monthly Sales Trend", "Month", "Sales", "monthly_sales.png"),
        ("product_sales", "Top 10 Products by Sales", "Product", "Sales", "top_10_products.png"),
        ("regional_sales", "Regional Sales", "Region", "Sales", "regional_sales.png"),
        ("category_sales", "Category-wise Sales", "Category", "Sales", "category_sales.png"),
    )
    for key, title, x_label, y_label, filename in chart_specs:
        if key not in results or results[key].empty:
            continue
        series = results[key]
        if key == "product_sales":
            series = series.head(10)
        if key == "monthly_sales":
            labels = series.index.astype(str)
            plt.figure(figsize=(11, 5))
            sns.lineplot(x=labels, y=series.to_numpy(), marker="o")
            plt.xticks(rotation=45, ha="right")
        else:
            plt.figure(figsize=(10, max(5, min(10, len(series) * 0.35))))
            sns.barplot(x=series.to_numpy(), y=series.index.astype(str), color="#4C72B0")
        plt.title(title)
        plt.xlabel(x_label if key == "monthly_sales" else y_label)
        plt.ylabel(y_label if key == "monthly_sales" else x_label)
        plt.tight_layout()
        destination = chart_dir / filename
        plt.savefig(destination, dpi=150)
        plt.close()
        saved.append(destination)

    sales_values = results["sales_values"].dropna()
    if not sales_values.empty:
        plt.figure(figsize=(9, 5))
        sns.histplot(sales_values, bins=min(30, max(5, int(np.sqrt(len(sales_values))))), kde=False)
        plt.title("Sales Distribution")
        plt.xlabel("Sales")
        plt.ylabel("Number of records")
        plt.tight_layout()
        destination = chart_dir / "sales_distribution.png"
        plt.savefig(destination, dpi=150)
        plt.close()
        saved.append(destination)
    return saved


def build_insights(results: dict) -> list:
    """Create concise findings only from metrics present in the analysis results."""
    insights = []
    columns = results["columns"]

    if "total_sales" in results:
        insights.append(f"Total recorded sales are {results['total_sales']:,.2f}.")
    if "total_orders" in results:
        qualifier = "distinct orders" if columns["order"] else "records (used as an order proxy)"
        insights.append(f"The dataset contains {results['total_orders']:,} {qualifier}.")
    if "average_order_value" in results:
        insights.append(
            f"Average order value is {results['average_order_value']:,.2f}, "
            "calculated as total sales divided by the available order count."
        )
    if "total_quantity" in results:
        insights.append(f"Total recorded quantity is {results['total_quantity']:,.2f}.")
    if "total_profit" in results:
        insights.append(f"Total recorded profit is {results['total_profit']:,.2f}.")

    monthly = results.get("monthly_sales")
    if monthly is not None and not monthly.empty:
        peak_month = monthly.idxmax()
        insights.append(
            f"The highest-sales month is {peak_month}, with "
            f"{monthly.loc[peak_month]:,.2f} in recorded sales."
        )
        if len(monthly) > 1:
            first_month, last_month = monthly.index[0], monthly.index[-1]
            change = monthly.iloc[-1] - monthly.iloc[0]
            direction = "higher" if change > 0 else "lower" if change < 0 else "the same"
            insights.append(
                f"Sales in {last_month} are {abs(change):,.2f} {direction} than in "
                f"{first_month}; this compares only the first and last observed months."
            )

    for key, label in (
        ("product_sales", "product"),
        ("regional_sales", "region"),
        ("category_sales", "category"),
    ):
        series = results.get(key)
        if series is not None and not series.empty:
            insights.append(
                f"The leading {label} by recorded sales is {series.index[0]} "
                f"({series.iloc[0]:,.2f})."
            )
    return insights[:8]


def write_insights(insights: list, unsupported: list, output_path: Path) -> Path:
    """Write generated observations along with unsupported metrics."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["EDA INSIGHTS (calculated from the selected CSV)", ""]
    if insights:
        lines.extend(f"{index}. {insight}" for index, insight in enumerate(insights, 1))
    else:
        lines.append("No business findings could be calculated from the available columns.")
    if unsupported:
        lines.extend(["", "Metrics not available or limited by source columns:"])
        lines.extend(f"- {item}" for item in unsupported)
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return output_path


def run_analysis(
    input_path: Optional[str] = None,
    chart_dir: Optional[str] = None,
    insights_path: Optional[str] = None,
) -> dict:
    """Load a CSV, calculate supported metrics, save charts, and write insights."""
    source = resolve_input_path(input_path, prefer_cleaned=True)
    data = read_csv(source)
    results = calculate_metrics(data)
    destination = (
        Path(chart_dir).expanduser()
        if chart_dir
        else PROJECT_ROOT / "reports" / "charts"
    )
    if not destination.is_absolute():
        destination = PROJECT_ROOT / destination
    charts = create_charts(results, destination.resolve())

    insights_destination = (
        Path(insights_path).expanduser()
        if insights_path
        else PROJECT_ROOT / "reports" / "eda_insights.txt"
    )
    if not insights_destination.is_absolute():
        insights_destination = PROJECT_ROOT / insights_destination
    insights = build_insights(results)
    write_insights(insights, results["unsupported"], insights_destination.resolve())

    print(f"Source: {source}")
    print(f"Rows: {len(data):,}; columns: {len(data.columns):,}")
    for key in (
        "total_sales",
        "total_orders",
        "total_quantity",
        "average_order_value",
        "total_profit",
    ):
        if key in results:
            value = (
                f"{results[key]:,}"
                if key == "total_orders"
                else f"{results[key]:,.2f}"
            )
            print(f"{key.replace('_', ' ').title()}: {value}")
    for key in ("monthly_sales", "product_sales", "regional_sales", "category_sales"):
        if key in results:
            print(f"\n{key.replace('_', ' ').title()}:\n{results[key].head(10)}")
    print(f"\nCharts saved: {len(charts)} in {destination.resolve()}")
    print(f"Insights saved to: {insights_destination.resolve()}")
    if results["unsupported"]:
        print("Some requested metrics are unsupported by the available columns.")
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input",
        help="Source or cleaned CSV path, relative to the project folder or absolute.",
    )
    parser.add_argument(
        "--charts",
        help="Chart output folder (default: reports/charts).",
    )
    parser.add_argument(
        "--insights",
        help="Insights output file (default: reports/eda_insights.txt).",
    )
    args = parser.parse_args()
    try:
        run_analysis(args.input, args.charts, args.insights)
    except (FileNotFoundError, ValueError) as error:
        print(f"Sales analysis failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
