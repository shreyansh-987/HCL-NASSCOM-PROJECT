# Final Submission Checklist

Evidence was checked in the project workspace on 23 November 2026. A row is
marked **PASS** only when the requested artifact exists and is supported by
observable evidence. Oracle and Power BI application execution were not performed
through this project environment.

| Requirement | Status | Evidence / reason |
|---|---|---|
| Top 10 products calculated correctly | NOT TESTED | The real source has Product Category but no product name/SKU; a product ranking is unsupported. |
| Monthly sales trend calculated correctly | PASS | 12 observed 2023 months plus January 2024 reconciled against the source. |
| Total sales match source within 0.1% | PASS | Original 456,000.00 and cleaned 456,000.00 differ by 0.0000%. |
| At least 5 KPIs implemented | NOT TESTED | DAX templates exist, but no PBIX or executed data model exists. The real source supports sales, orders, quantity, AOV, and Sales Records; profit is unavailable. |
| At least 3 slicers implemented | NOT TESTED | Layout guide describes them; no PBIX exists. Actual CSV supports Date and Product Category, but Region is unavailable. |
| Row counts reconciled across CSV, Oracle, and Power BI | NOT TESTED | CSV source/cleaned counts both equal 1,000. Oracle and Power BI outputs are not available. |
| ER or star-schema diagram | PASS | SQL definitions, Mermaid ER source, and generated `docs/database_schema.png` exist and match the star schema. |
| Python cleaning script/notebook | PASS | Cleaning scripts and both notebooks exist; execution requires a real CSV. |
| Oracle SQL DDL, loading, queries, and views | PASS (file level) | Five SQL scripts exist. Database execution is NOT TESTED. |
| Power BI PBIX with slicers and drill-down | FAIL | Power BI Desktop/PBIX was not available and no PBIX exists. |
| Data-quality report | PASS | 1,000 original and cleaned rows; 0 duplicates, missing values, and invalid dates; sales reconcile exactly. |
| Insights summary | PASS | Actual findings are recorded in `eda_insights.txt` and `business_insights.md`. |
| README | PASS | README is present and documents setup and manual steps. |
| GitHub repository | NOT TESTED | Git upload requires user credentials and repository creation. |
| Demo video | FAIL | No demo video was supplied. |