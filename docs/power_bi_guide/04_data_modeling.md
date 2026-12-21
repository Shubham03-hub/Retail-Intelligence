# Model

One-to-many, single direction: dim_date[date] > fact_sales[order_date]; dim_product[sku] > fact_sales[sku]; dim_customer[customer_id] > fact_sales[customer_id].
Mark dim_date as the date table.

```mermaid
erDiagram
 dim_date ||--o{ fact_sales : order_date
 dim_product ||--o{ fact_sales : sku
 dim_customer ||--o{ fact_sales : customer_id
```
