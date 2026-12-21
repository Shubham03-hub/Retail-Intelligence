# Pages

1. Executive: cards (Net Sales, Orders, AOV, Margin %), line by dim_date[month], region slicer. Check totals against reports/overview.csv.
2. Product/region: matrix category > sku with Net Sales and Margin %; bar by region; enable drill-down.
3. Customers: import reports/rfm_customers.csv, relate on customer_id, chart customers by segment. Cohort matrix: import reports/cohort.csv (cohort x month_no).
4. Inventory: import reports/inventory_risk.csv; table of sku, days_cover, status with red fill for stockout risk.
Drill-through: add a product page with sku in the drill-through well. Slicers: month, region, category.
