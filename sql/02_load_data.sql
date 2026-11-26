-- Load procedure:
-- 1. Run 01_create_tables.sql once in the target schema.
-- 2. In SQL Developer, right-click SALES_STAGE > Import Data and choose the
--    cleaned_sales.csv file. Map CSV headers to the canonical target columns
--    listed in 01_create_tables.sql. Do not map source_row_id; Oracle generates
--    it. Set the date format to match the CSV (the Python cleaner writes dates
--    in ISO form). Leave unavailable optional columns unmapped/NULL.
-- 3. Check the import row count, then run this script using F5 (Run Script).
-- If re-importing the same file, first delete and commit the old staging rows:
--     DELETE FROM sales_stage;
--     COMMIT;
-- Do not run that cleanup when you need to retain the previously staged data.
--
-- This script rebuilds the dimensions and fact table from the current stage.
-- The source staging records are retained. Run validation script 05 afterwards.

WHENEVER SQLERROR EXIT SQL.SQLCODE ROLLBACK
SET DEFINE OFF

DELETE FROM fact_sales;
DELETE FROM dim_product;
DELETE FROM dim_category;
DELETE FROM dim_region;
DELETE FROM dim_date;

INSERT INTO dim_date (
    date_key,
    calendar_date,
    year_number,
    quarter_number,
    month_number,
    month_name,
    month_start
)
SELECT TO_NUMBER(TO_CHAR(calendar_date, 'YYYYMMDD')),
       calendar_date,
       EXTRACT(YEAR FROM calendar_date),
       TO_NUMBER(TO_CHAR(calendar_date, 'Q')),
       EXTRACT(MONTH FROM calendar_date),
       TO_CHAR(calendar_date, 'FMMonth'),
       TRUNC(calendar_date, 'MM')
FROM (
    SELECT DISTINCT TRUNC(order_date) AS calendar_date
    FROM sales_stage
    WHERE order_date IS NOT NULL
);

INSERT INTO dim_product (product_name)
SELECT DISTINCT TRIM(product_name)
FROM sales_stage
WHERE product_name IS NOT NULL;

INSERT INTO dim_category (category_name)
SELECT DISTINCT TRIM(category_name)
FROM sales_stage
WHERE category_name IS NOT NULL;

INSERT INTO dim_region (region_name)
SELECT DISTINCT TRIM(region_name)
FROM sales_stage
WHERE region_name IS NOT NULL;

INSERT INTO fact_sales (
    source_row_id,
    date_key,
    product_key,
    category_key,
    region_key,
    order_id,
    quantity,
    sales_amount,
    profit_amount
)
SELECT s.source_row_id,
       d.date_key,
       p.product_key,
       c.category_key,
       r.region_key,
       TRIM(s.order_id),
       s.quantity,
       s.sales_amount,
       s.profit_amount
FROM sales_stage s
LEFT JOIN dim_date d
    ON d.calendar_date = TRUNC(s.order_date)
LEFT JOIN dim_product p
    ON p.product_name = TRIM(s.product_name)
LEFT JOIN dim_category c
    ON c.category_name = TRIM(s.category_name)
LEFT JOIN dim_region r
    ON r.region_name = TRIM(s.region_name);

COMMIT;

PROMPT Load complete. Run 05_validation.sql and review its row-count and sales reconciliation results.
