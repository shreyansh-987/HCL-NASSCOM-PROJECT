-- Reconciliation checks to run after loading SALES_STAGE with 02_load_data.sql.
-- Review each result. Expected differences should be investigated, not ignored.

-- Source stage row count vs. fact row count. The loader preserves every staged row.
SELECT (SELECT COUNT(*) FROM sales_stage) AS stage_rows,
       (SELECT COUNT(*) FROM fact_sales) AS fact_rows,
       (SELECT COUNT(*) FROM sales_stage)
           - (SELECT COUNT(*) FROM fact_sales) AS row_count_difference
FROM dual;

-- Source and fact sales totals. SUM ignores NULL sales values in both tables.
SELECT (SELECT COUNT(sales_amount) FROM sales_stage) AS stage_sales_value_count,
       (SELECT COUNT(sales_amount) FROM fact_sales) AS fact_sales_value_count,
       (SELECT SUM(sales_amount) FROM sales_stage) AS stage_total_sales,
       (SELECT SUM(sales_amount) FROM fact_sales) AS fact_total_sales,
       NVL((SELECT SUM(sales_amount) FROM sales_stage), 0)
           - NVL((SELECT SUM(sales_amount) FROM fact_sales), 0)
           AS sales_difference
FROM dual;

-- Missing optional values and invalid/unmapped dates after import.
SELECT COUNT(*) AS staged_rows,
       COUNT(order_id) AS rows_with_order_id,
       COUNT(order_date) AS rows_with_order_date,
       COUNT(product_name) AS rows_with_product,
       COUNT(category_name) AS rows_with_category,
       COUNT(region_name) AS rows_with_region,
       COUNT(quantity) AS rows_with_quantity,
       COUNT(sales_amount) AS rows_with_sales,
       COUNT(profit_amount) AS rows_with_profit
FROM sales_stage;

-- Foreign-key/mapping check: all source rows should have a fact row even when
-- an optional dimension value is absent (then its fact key remains NULL).
SELECT s.source_row_id
FROM sales_stage s
LEFT JOIN fact_sales f
    ON f.source_row_id = s.source_row_id
WHERE f.source_row_id IS NULL;

-- Detail-level reconciliation; this should return no rows after an exact load.
SELECT s.source_row_id,
       s.sales_amount AS stage_sales,
       f.sales_amount AS fact_sales
FROM sales_stage s
LEFT JOIN fact_sales f
    ON f.source_row_id = s.source_row_id
WHERE f.source_row_id IS NULL
   OR NVL(f.sales_amount, -999999999999999999)
      <> NVL(s.sales_amount, -999999999999999999);

-- Fact keys without a dimension row should be prevented by foreign keys.
SELECT COUNT(*) AS orphan_date_keys
FROM fact_sales f
LEFT JOIN dim_date d
    ON d.date_key = f.date_key
WHERE f.date_key IS NOT NULL
  AND d.date_key IS NULL;
