SELECT ROUND(SUM(net_sales)::numeric,2) net_sales, COUNT(DISTINCT order_id) FILTER (WHERE is_return=0) orders FROM fact_sales;
SELECT region, ROUND(SUM(net_sales)::numeric) net_sales FROM fact_sales GROUP BY 1 ORDER BY 2 DESC;
SELECT substr(order_date,1,7) AS month, ROUND(SUM(net_sales)::numeric) net_sales FROM fact_sales GROUP BY 1 ORDER BY 1;
SELECT p.category, ROUND(SUM(f.net_sales)::numeric) net_sales FROM fact_sales f JOIN dim_product p USING(sku) GROUP BY 1 ORDER BY 2 DESC;
WITH s AS (SELECT DISTINCT customer_id c, date_trunc('month', order_date::date) m FROM fact_sales WHERE is_return=0 AND customer_id<>'UNKNOWN'),
f AS (SELECT c, MIN(m) first FROM s GROUP BY c)
SELECT first cohort, (extract(year FROM age(m,first))*12+extract(month FROM age(m,first)))::int month_no, COUNT(*) customers FROM s JOIN f USING(c) GROUP BY 1,2 ORDER BY 1,2 LIMIT 20;
WITH sold AS (SELECT sku, SUM(quantity)/90.0 per_day FROM fact_sales WHERE order_date::date > (SELECT MAX(order_date::date) FROM fact_sales)-90 GROUP BY sku)
SELECT sku, stock_on_hand, ROUND(stock_on_hand/per_day,1) days_cover FROM dim_product LEFT JOIN sold USING(sku) ORDER BY 3 LIMIT 10;
