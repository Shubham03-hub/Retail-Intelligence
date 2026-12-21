# Data dictionary
| Field | Meaning |
|---|---|
| order_id | prefix O order, C return, L simulated live |
| order_date | YYYY-MM-DD |
| customer_id | UNKNOWN when missing |
| region, sku, category | geography and product |
| quantity | negative on returns |
| unit_price, discount | INR, fraction |
| net_sales | quantity x price x (1-discount) |
| unit_cost, margin | synthetic cost; net_sales - quantity x cost |
| is_return, is_synthetic | flags |
| stock_on_hand | synthetic snapshot |

# Metrics
Net sales: sum of net_sales (returns deducted). Orders: distinct non-return ids. AOV: sales before returns / orders. Units per order: sold units / orders. Return rate: returned / sold units. Repeat rate: identified customers with 2+ orders / identified customers. Margin %: margin / net sales. Days cover: stock / average daily units over 90 days.

Provenance: src/generate.py, seed 42. No external source, so no licence applies to the data.
