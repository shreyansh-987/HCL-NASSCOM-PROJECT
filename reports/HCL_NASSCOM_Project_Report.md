# HCL NASSCOM Training Project Report

## Cover Page

**Project Title:** Sales Performance Dashboard – Retail and E-commerce Analytics  
**Institution:** ABES Engineering College  
**Programme:** B.Tech CSE (Data Science)  
**Training Organisation:** HCL NASSCOM  
**Student Name:** [Student Name]  
**Roll Number:** [Roll Number]  
**Section:** [Section]  
**Submission Year:** [Academic Year]

---

## 1. Problem Statement

Retail and e-commerce businesses collect sales transactions across products,
customers, regions, categories, and time periods. The data must be cleaned,
analysed, stored in a structured database, and presented as usable insights.
This project provides a Python, Oracle SQL, and Power BI framework for that
workflow.

The verified Kaggle source contains 1,000 synthetic retail transactions.
The project reports only measures supported by the available columns and
explicitly records unsupported product-name, region, and profit analysis.

## 2. Objectives

- Inspect and clean a real retail sales CSV.
- Calculate supported sales, order, quantity, profit, and average-order metrics.
- Identify top products and monthly, regional, and category performance.
- Design a fact-and-dimension database schema in Oracle.
- Create reporting views and validation queries.
- Prepare a professional Power BI dashboard with five supported KPI cards,
  required visualizations, slicers, and drill-down.
- Record limitations and reconcile outputs without fabricating results.

## 3. Technology Stack

- Python 3
- Pandas and NumPy
- Matplotlib and Seaborn
- Jupyter Notebook
- Oracle SQL and Oracle SQL Developer
- Oracle Database
- Power BI Desktop
- DAX
- Mermaid for database-schema documentation

## 4. Dataset Description
The project uses `retail_sales_dataset.csv`, downloaded from the Mohammad Talib
Kaggle “Retail Sales Dataset.” Kaggle identifies the source as a synthetic retail
dataset under CC0: Public Domain.

The 1,000-row file contains transaction ID, date, customer ID, gender, age,
product category, quantity, price per unit, and total amount. It does not contain
a product name/SKU, region/location, or profit field.

The original CSV is preserved; `dataset/cleaned_sales.csv` is a derived file.
The cleaned CSV should be used for Oracle and Power BI reconciliation.

## 5. Data-Cleaning Methodology

The cleaning process standardizes column names, removes leading and trailing
whitespace from text, removes exact duplicate rows, detects date-like columns,
and converts likely numeric fields. Invalid dates and unparseable values become
missing values. Missing values are not imputed. Negative sales values are
retained because they may represent returns or adjustments.

All cleaning decisions are reported in `reports/data_quality_report.txt`.

## 6. Exploratory Data Analysis

The Python module calculates only measures supported by actual columns:

- Total sales
- Distinct or available order count
- Total quantity
- Average order value
- Total profit
- Monthly sales
- Top 10 products
- Region-wise sales
- Category-wise sales

Supported charts include monthly sales trend, top products, regional sales,
category sales, and sales distribution.

## 7. Database Design

The Oracle design uses `SALES_STAGE` plus a star-style structure:

- `DIM_DATE`
- `DIM_PRODUCT`
- `DIM_CATEGORY`
- `DIM_REGION`
- `FACT_SALES`

Primary keys are used for each dimension and fact table. Foreign keys in
`FACT_SALES` reference staging and dimension tables. The fact grain is one cleaned
source record. Optional dimension values remain nullable.

The Mermaid ER source is in `docs/database_schema.mmd`.

## 8. Oracle SQL Implementation

The SQL module provides table creation, staged loading, analytics queries,
reporting views, and reconciliation checks. Queries demonstrate:

- SELECT and WHERE
- GROUP BY and HAVING
- INNER JOIN and LEFT JOIN
- DENSE_RANK and RANK
- Aggregate window functions

SQL execution requires an Oracle database and SQL Developer connection.

## 9. Power BI Dashboard Design

The prepared dashboard specification uses:

- Total Sales
- Total Orders or an available fallback
- Total Quantity or an available fallback
- Average Order Value
- Total Profit if profit exists, otherwise a distinct supported KPI
- Monthly sales line chart
- Top 10 products bar chart
- Region-wise sales bar chart/map
- Category-wise sales donut chart
- Region, category, and date slicers
- Drill-down hierarchy where source fields support it

The final PBIX must be created and saved using Power BI Desktop.

## 10. KPI Definitions

- **Total Sales:** sum of verified sales/revenue amounts.
- **Total Orders:** distinct nonblank order/transaction IDs.
- **Total Quantity:** sum of verified quantity or units.
- **Average Order Value:** total sales divided by distinct orders.
- **Total Profit:** sum of a real profit amount, if available.

Without a profit column or order ID, the dashboard must use only supported
fallback measures such as Sales Records or Unique Products.

## 11. Data Validation

`python/validate_results.py` compares original and cleaned row counts, missing
values, duplicate records, invalid dates, sales totals, top products, and
monthly totals. It can also compare exported Oracle and Power BI result CSVs.

The permitted reconciliation tolerance is 0.1%. Returns and refunds are
included consistently with the negative-value treatment selected by the
cleaning process.

## 12. Business Insights

The verified dataset has total sales of 456,000, 2,514 units sold, and 1,000
distinct transaction IDs. Average order value is 456.00. Electronics leads
category sales at 156,905, followed by Clothing at 155,580 and Beauty at
143,515. May 2023 is the highest-sales month at 53,150.

Detailed and evidence-limited findings are recorded in
`reports/business_insights.md` and `reports/eda_insights.txt`.

## 13. Limitations

- The supplied Kaggle CSV is synthetic, not a real company dataset.
- Product-name/SKU, region/location, and profit fields are unavailable.
- Oracle and Power BI execution was not performed.
- A final PBIX was not created.
- Dataset currency and business meaning were not confirmed.
- Unsupported fields must remain blank rather than estimated.

## 14. Future Scope

- Add automated Python unit tests.
- Use Oracle Data Pump or external tables for larger loads.
- Add incremental refresh and scheduled Power BI refresh.
- Add data-quality dashboards and anomaly alerts.
- Extend the model for customer-level or transaction-level analysis.
- Add time-series forecasting after sufficient historical data are available.

## 15. Conclusion

The project provides reusable and verified Python cleaning, analysis,
validation, Oracle SQL, documentation, and Power BI design assets. Database
execution and final PBIX publication remain manual application tasks.

## 16. References

- Kaggle dataset source selected and recorded by the student.
- Pandas documentation: https://pandas.pydata.org/docs/
- Oracle SQL Developer documentation: https://docs.oracle.com/en/database/oracle/sql-developer/
- Oracle Database Free: https://www.oracle.com/database/free/
- Power BI Desktop documentation: https://learn.microsoft.com/en-us/power-bi/
- Microsoft Power BI Desktop download: https://www.microsoft.com/download/details.aspx?id=58494