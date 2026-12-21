# Lesson 1: grain and KPIs
Grain = what one row means. Here: one product line. Order A with 3 products = 3 rows, so COUNT(*) is 3 and COUNT(DISTINCT order_id) is 1.
AOV = sales / distinct orders. Sales of 900 over 3 rows in 1 order: AOV is 900, not 300.
Exercise: write SQL for AOV by region. Answer:
    SELECT region, SUM(net_sales)/COUNT(DISTINCT order_id) FROM fact_sales WHERE is_return=0 GROUP BY region;
Interview question: why can a join change a SUM? (A many-side match duplicates rows.)
