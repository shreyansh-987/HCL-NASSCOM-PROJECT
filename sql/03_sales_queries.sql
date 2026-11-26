-- Oracle SQL reporting queries for the star schema built by scripts 01 and 02.
-- Run the full file with F5 (Run Script) in SQL Developer.

-- Total sales (negative amounts, if any, are included as stored).
SELECT SUM(sales_amount) AS total_sales
FROM fact_sales;

-- Total distinct orders. If order_id was unavailable in the CSV, the result
-- cannot represent a true order count; check the staged column before reporting.
SELECT COUNT(DISTINCT order_id) AS total_orders
FROM fact_sales
WHERE order_id IS NOT NULL;

-- Monthly sales, with a running total (analytic/window function).
SELECT d.year_number,
       d.month_number,
       d.month_start,
       SUM(f.sales_amount) AS monthly_sales,
       SUM(SUM(f.sales_amount)) OVER (
           ORDER BY d.month_start
           ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS running_sales
FROM fact_sales f
INNER JOIN dim_date d
    ON d.date_key = f.date_key
GROUP BY d.year_number, d.month_number, d.month_start
ORDER BY d.month_start;

-- Top 10 products using DENSE_RANK. HAVING excludes products with no numeric
-- sales; the sales threshold itself is not arbitrarily chosen.
WITH product_totals AS (
    SELECT p.product_name,
           SUM(f.sales_amount) AS total_sales
    FROM fact_sales f
    INNER JOIN dim_product p
        ON p.product_key = f.product_key
    GROUP BY p.product_name
    HAVING SUM(f.sales_amount) IS NOT NULL
),
ranked_products AS (
    SELECT product_name,
           total_sales,
           DENSE_RANK() OVER (ORDER BY total_sales DESC) AS sales_rank
    FROM product_totals
)
SELECT product_name, total_sales, sales_rank
FROM ranked_products
WHERE sales_rank <= 10
ORDER BY sales_rank, product_name;

-- Region-wise sales. LEFT JOIN preserves fact rows without a source region.
SELECT NVL(r.region_name, '(not supplied)') AS region_name,
       SUM(f.sales_amount) AS total_sales
FROM fact_sales f
LEFT JOIN dim_region r
    ON r.region_key = f.region_key
GROUP BY NVL(r.region_name, '(not supplied)')
ORDER BY total_sales DESC NULLS LAST;

-- Category-wise sales.
SELECT NVL(c.category_name, '(not supplied)') AS category_name,
       SUM(f.sales_amount) AS total_sales
FROM fact_sales f
LEFT JOIN dim_category c
    ON c.category_key = f.category_key
GROUP BY NVL(c.category_name, '(not supplied)')
ORDER BY total_sales DESC NULLS LAST;

-- Average order value = total recorded sales / distinct non-null order IDs.
-- This requires order IDs and sales values in the source.
SELECT SUM(sales_amount)
           / NULLIF(COUNT(DISTINCT order_id), 0) AS average_order_value
FROM fact_sales;

-- SELECT, WHERE, GROUP BY, HAVING, INNER JOIN, and an aggregate filter example.
SELECT c.category_name,
       COUNT(*) AS sales_lines,
       SUM(f.sales_amount) AS total_sales
FROM fact_sales f
INNER JOIN dim_category c
    ON c.category_key = f.category_key
WHERE f.sales_amount IS NOT NULL
GROUP BY c.category_name
HAVING SUM(f.sales_amount) > 0
ORDER BY total_sales DESC;

-- Demonstrate RANK and a partitioned window total for each region.
SELECT NVL(r.region_name, '(not supplied)') AS region_name,
       p.product_name,
       SUM(f.sales_amount) AS product_sales_in_region,
       RANK() OVER (
           PARTITION BY r.region_key
           ORDER BY SUM(f.sales_amount) DESC
       ) AS product_rank_in_region,
       SUM(SUM(f.sales_amount)) OVER (
           PARTITION BY r.region_key
       ) AS region_sales
FROM fact_sales f
LEFT JOIN dim_region r
    ON r.region_key = f.region_key
LEFT JOIN dim_product p
    ON p.product_key = f.product_key
GROUP BY r.region_key, r.region_name, p.product_name
ORDER BY region_name, product_rank_in_region;
