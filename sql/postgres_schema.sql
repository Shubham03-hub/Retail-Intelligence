DROP TABLE IF EXISTS fact_sales, dim_product, dim_customer, dim_date;
CREATE TABLE dim_product (sku text PRIMARY KEY, category text, list_price numeric, unit_cost numeric, stock_on_hand int);
CREATE TABLE dim_customer (customer_id text PRIMARY KEY);
CREATE TABLE dim_date (date text PRIMARY KEY, year int, month text);
CREATE TABLE fact_sales (order_id text, order_date text REFERENCES dim_date, customer_id text REFERENCES dim_customer, region text,
 sku text REFERENCES dim_product, quantity int, unit_price numeric, discount numeric, is_synthetic int, is_return int,
 net_sales double precision, unit_cost numeric, margin double precision);
\copy dim_product FROM 'data/processed/dim_product.csv' CSV HEADER
\copy dim_customer FROM 'data/processed/dim_customer.csv' CSV HEADER
\copy dim_date FROM 'data/processed/dim_date.csv' CSV HEADER
\copy fact_sales FROM 'data/processed/fact_sales.csv' CSV HEADER
