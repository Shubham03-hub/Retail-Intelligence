# Connect

Install Power BI Desktop (Windows). Get data > Text/CSV > load the four `data/processed/*.csv` files with `fact_` or `dim_` names (Import mode).
In Power Query check types: dates = Date, quantity = Whole number, money = Decimal. Close & Apply.

Use Import mode: the data is small. DirectQuery would need the PostgreSQL load.
