# DAX

```
Net Sales = SUM(fact_sales[net_sales])                      -- after discounts and returns
Orders = CALCULATE(DISTINCTCOUNT(fact_sales[order_id]), fact_sales[is_return]=0)
AOV = DIVIDE(CALCULATE([Net Sales], fact_sales[is_return]=0), [Orders])   -- before returns
Units per Order = DIVIDE(CALCULATE(SUM(fact_sales[quantity]), fact_sales[is_return]=0), [Orders])
Return Rate = DIVIDE(-CALCULATE(SUM(fact_sales[quantity]), fact_sales[is_return]=1) + 0, CALCULATE(SUM(fact_sales[quantity]), fact_sales[is_return]=0))
Margin % = DIVIDE(SUM(fact_sales[margin]), [Net Sales])
Net Sales LY = CALCULATE([Net Sales], SAMEPERIODLASTYEAR(dim_date[date]))
YoY % = DIVIDE([Net Sales] - [Net Sales LY], [Net Sales LY])
```
Example: two sale lines of 100 and 50 with one return of -50 give Net Sales 100.
Filter context: every slicer recalculates these. December 2026 has no data, so compare full months only.

More measures:
```
MoM % = VAR p = CALCULATE([Net Sales], DATEADD(dim_date[date], -1, MONTH)) RETURN DIVIDE([Net Sales]-p, p)
Sales YTD = TOTALYTD([Net Sales], dim_date[date])
Customers = CALCULATE(DISTINCTCOUNT(fact_sales[customer_id]), fact_sales[customer_id]<>"UNKNOWN", fact_sales[is_return]=0)
Category Share = DIVIDE([Net Sales], CALCULATE([Net Sales], ALL(dim_product)))
```
MoM compares with the previous month (110 after 100 = 10%). YTD restarts each January. Customers ignores unidentified buyers. Category Share keeps date and region filters but ignores product filters. Use MoM and YTD on trend visuals, Share in the category matrix.
