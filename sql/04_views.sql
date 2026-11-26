-- Oracle reporting views. Views are read-only query definitions unless
-- additional DML rules/triggers are introduced.

WHENEVER SQLERROR EXIT SQL.SQLCODE ROLLBACK
SET DEFINE OFF

CREATE OR REPLACE VIEW vw_sales_kpi AS
SELECT COUNT(*) AS sales_line_count,
       COUNT(DISTINCT order_id) AS total_orders,
       SUM(quantity) AS total_quantity,
       SUM(sales_amount) AS total_sales,
       SUM(profit_amount) AS total_profit,
       SUM(sales_amount)
           / NULLIF(COUNT(DISTINCT order_id), 0) AS average_order_value
FROM fact_sales;

CREATE OR REPLACE VIEW vw_monthly_sales AS
SELECT d.year_number,
       d.quarter_number,
       d.month_number,
       d.month_name,
       d.month_start,
       SUM(f.sales_amount) AS total_sales,
       COUNT(DISTINCT f.order_id) AS total_orders,
       SUM(f.quantity) AS total_quantity
FROM fact_sales f
INNER JOIN dim_date d
    ON d.date_key = f.date_key
GROUP BY d.year_number,
         d.quarter_number,
         d.month_number,
         d.month_name,
         d.month_start;

CREATE OR REPLACE VIEW vw_product_sales_ranked AS
SELECT p.product_key,
       p.product_name,
       SUM(f.sales_amount) AS total_sales,
       DENSE_RANK() OVER (ORDER BY SUM(f.sales_amount) DESC) AS sales_rank
FROM dim_product p
INNER JOIN fact_sales f
    ON f.product_key = p.product_key
GROUP BY p.product_key, p.product_name;

CREATE OR REPLACE VIEW vw_region_sales AS
SELECT r.region_key,
       r.region_name,
       COUNT(f.sales_line_key) AS sales_line_count,
       SUM(f.sales_amount) AS total_sales,
       COUNT(DISTINCT f.order_id) AS total_orders
FROM dim_region r
LEFT JOIN fact_sales f
    ON f.region_key = r.region_key
GROUP BY r.region_key, r.region_name;

CREATE OR REPLACE VIEW vw_category_sales AS
SELECT c.category_key,
       c.category_name,
       COUNT(f.sales_line_key) AS sales_line_count,
       SUM(f.sales_amount) AS total_sales,
       COUNT(DISTINCT f.order_id) AS total_orders
FROM dim_category c
LEFT JOIN fact_sales f
    ON f.category_key = c.category_key
GROUP BY c.category_key, c.category_name;
