# Sales Performance Dashboard – Retail and E-commerce Analytics

An HCL NASSCOM academic project for cleaning, analysing, validating, and
presenting retail and e-commerce sales data. The project combines Python,
Oracle SQL, and Power BI.

## Project Overview

The solution is designed to:

- preserve the original Kaggle CSV;
- create a cleaned CSV with standardised column names;
- calculate supported sales metrics and charts;
- validate cleaned results against the source;
- load the data into an Oracle star-style schema;
- prepare a Power BI report with KPIs, visualizations, slicers, and drill-down.

The verified Kaggle synthetic source is included. It contains 1,000 retail
transactions and supports sales, orders, quantity, average order value, date,
and category analysis. Product-name/SKU, region/location, and profit fields are
not present.

## Objectives

- Analyse sales performance without fabricating missing values.
- Identify top products and monthly, regional, and category performance.
- Build a documented and reproducible data-validation workflow.
- Demonstrate Oracle SQL schema, loading, queries, views, and reconciliation.
- Produce a professional Power BI dashboard specification and DAX formulas.

## Features

- Reusable Python cleaning and quality modules
- Jupyter notebooks for cleaning and EDA
- Supported-metric detection based on actual CSV columns
- Automatic chart generation
- Oracle staging and star-schema SQL
- Reporting views and reconciliation queries
- Power BI canonical field mapping and DAX measures
- Evidence-based submission checklist

## Technology Stack

- Python 3
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Jupyter Notebook
- Oracle Database
- Oracle SQL Developer
- Power BI Desktop
- DAX
- Mermaid

## Folder Structure

```text
HCL_Sales_Performance_Dashboard/
├── dataset/                 Original and cleaned CSV files
├── python/                  Cleaning, quality, EDA, and validation scripts
├── notebooks/               Cleaning and EDA notebooks
├── reports/                 Insights, validation, and academic report
├── sql/                     Oracle DDL, loading, queries, views, validation
├── powerbi/                 Dashboard guide, DAX, layout, and future PBIX location
├── docs/                    Mermaid database diagram
├── requirements.txt
└── README.md
```

## Dataset Source
The project currently includes
[retail_sales_dataset.csv](dataset/retail_sales_dataset.csv), downloaded from
[Kaggle: Retail Sales Dataset](https://www.kaggle.com/datasets/mohammadtalib786/retail-sales-dataset).
The Kaggle record identifies it as a synthetic retail dataset with a CC0: Public
Domain license.

Observed columns are `Transaction ID`, `Date`, `Customer ID`, `Gender`, `Age`,
`Product Category`, `Quantity`, `Price per Unit`, and `Total Amount`. The dataset
has no product name/SKU, region/location, or profit field.

## Installation

Open a terminal in this project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If virtual-environment activation is unavailable, use
`.venv\Scripts\python.exe` for Python commands.

## Run Python Scripts

With one source CSV in `dataset/`:

```powershell
python python\data_cleaning.py
python python\data_quality.py
python python\sales_analysis.py
python python\validate_results.py
```

With a named source CSV:

```powershell
python python\data_cleaning.py --input dataset\your_file.csv
python python\data_quality.py --input dataset\your_file.csv
python python\validate_results.py --input dataset\your_file.csv --cleaned dataset\cleaned_sales.csv
```

To compare exported Oracle or Power BI result files:

```powershell
python python\validate_results.py --input dataset\your_file.csv --cleaned dataset\cleaned_sales.csv --oracle-csv oracle_export.csv --powerbi-csv powerbi_export.csv
```

The cleaning script creates `dataset/cleaned_sales.csv`. The analysis script
creates charts in `reports/charts/` and writes `reports/eda_insights.txt`.
Validation writes `reports/validation_report.txt` and
`reports/data_quality_report.txt`.

Negative sales are retained and interpreted consistently as possible returns,
refunds, or adjustments, subject to final review of the real dataset.

## Execute Oracle SQL

1. Install Oracle Database Free or use an approved Oracle database.
2. Install Oracle SQL Developer.
3. Create and test a SQL Developer connection.
4. Open `sql/01_create_tables.sql` and run it with F5.
5. Import `dataset/cleaned_sales.csv` into `SALES_STAGE`, mapping only columns
   that exist and skipping generated `SOURCE_ROW_ID`.
6. Run `sql/02_load_data.sql`, then 03–05 in order.
7. Review row-count, missing-value, and sales-reconciliation outputs.

No SQL execution is claimed in this repository.

## Open the Power BI Dashboard

Install Power BI Desktop and follow `powerbi/dashboard_guide.md`. Import the
cleaned CSV, verify data types, add the supported DAX measures, configure
slicers and drill-down, then save manually:

```text
powerbi/Sales_Performance_Dashboard.pbix
```

The Python project and Markdown guides do not generate a PBIX file.

## Screenshots

Place approved dashboard screenshots in `reports/screenshots/` and add them
to this section after the dashboard is manually verified.

## Results and Findings

Current status: **CSV, Python, and generated artifact validation passed**.
Original and cleaned total sales both equal 456,000, with no missing values,
duplicate records, or invalid dates. Oracle and Power BI application execution
remain untested until database exports and a PBIX are supplied.

Verified outputs include:

- `reports/validation_report.txt`
- `reports/data_quality_report.txt`
- `reports/eda_insights.txt`
- `reports/business_insights.md`
- `reports/recommendations.md`

## Author Information

- **Student:** [Student Name]
- **Roll Number:** [Roll Number]
- **Section:** [Section]
- **Institution:** ABES Engineering College
- **Course:** B.Tech CSE (Data Science)
- **Academic Year:** [Academic Year]

## Submission Checklist

See `reports/final_submission_checklist.md` for evidence-based PASS, FAIL, and
NOT TESTED statuses.
