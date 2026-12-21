-- name: overview
SELECT ROUND(SUM(net_sales),2) net_sales,
 COUNT(DISTINCT CASE WHEN is_return=0 THEN order_id END) orders,
 ROUND(SUM(CASE WHEN is_return=0 THEN net_sales END)/COUNT(DISTINCT CASE WHEN is_return=0 THEN order_id END),2) aov,
 ROUND(1.0*SUM(CASE WHEN is_return=0 THEN quantity END)/COUNT(DISTINCT CASE WHEN is_return=0 THEN order_id END),2) units_per_order,
 ROUND(-1.0*SUM(CASE WHEN is_return=1 THEN quantity ELSE 0 END)/SUM(CASE WHEN is_return=0 THEN quantity END),4) return_rate,
 ROUND(SUM(margin)/SUM(net_sales),4) margin_pct FROM fact_sales;
-- name: repeat_rate
SELECT ROUND(AVG(n>1),4) repeat_rate FROM (SELECT customer_id, COUNT(DISTINCT order_id) n
 FROM fact_sales WHERE is_return=0 AND customer_id<>'UNKNOWN' GROUP BY 1);
-- name: monthly
SELECT substr(order_date,1,7) month, ROUND(SUM(net_sales)) net_sales FROM fact_sales GROUP BY 1 ORDER BY 1;
-- name: category
SELECT p.category, ROUND(SUM(f.net_sales)) net_sales,
 ROUND(100*SUM(f.net_sales)/(SELECT SUM(net_sales) FROM fact_sales),1) share_pct,
 ROUND(100*SUM(f.margin)/SUM(f.net_sales),1) margin_pct
FROM fact_sales f JOIN dim_product p USING(sku) GROUP BY 1 ORDER BY 2 DESC;
-- name: region
SELECT region, ROUND(SUM(net_sales)) net_sales FROM fact_sales GROUP BY 1 ORDER BY 2 DESC;
-- name: cohort
WITH s AS (SELECT customer_id c, substr(order_date,1,7) m FROM fact_sales WHERE is_return=0 AND customer_id<>'UNKNOWN'),
f AS (SELECT c, MIN(m) first FROM s GROUP BY c)
SELECT first cohort, (substr(m,1,4)-substr(first,1,4))*12 + substr(m,6)-substr(first,6) month_no,
 COUNT(DISTINCT s.c) customers FROM s JOIN f USING(c) GROUP BY 1,2 ORDER BY 1,2;
-- name: inventory_risk
WITH sold AS (SELECT sku, SUM(quantity)/90.0 per_day FROM fact_sales
 WHERE order_date > date((SELECT MAX(order_date) FROM fact_sales),'-90 day') GROUP BY sku)
SELECT p.sku, p.category, p.stock_on_hand, ROUND(p.stock_on_hand/s.per_day,1) days_cover,
 CASE WHEN p.stock_on_hand/s.per_day<15 THEN 'stockout risk'
      WHEN s.per_day IS NULL OR p.stock_on_hand/s.per_day>120 THEN 'overstock' ELSE 'ok' END status
FROM dim_product p LEFT JOIN sold s USING(sku) ORDER BY days_cover;
