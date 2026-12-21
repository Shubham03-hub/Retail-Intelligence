# Business requirements (assumed: no real stakeholders were interviewed)
| Stakeholder | Question | KPI | Acceptance criterion |
|---|---|---|---|
| Sales head | What drives revenue? | Net sales, AOV | Dashboard total equals fact table total |
| Category manager | Which products perform? | Share, margin % | Category totals add up to net sales |
| Regional manager | Where is growth? | Sales by region, month | All 4 regions shown |
| Marketing | Who is valuable? | RFM, repeat rate | UNKNOWN customers excluded |
| Supply chain | Where is stock risk? | Days cover | Below 15 = stockout risk, above 120 = overstock |

As-is (assumed): manual spreadsheets. To-be: one reproducible pipeline and dashboard.
Risks: synthetic data; stock is one snapshot; no promotion control group. ROI is not estimated (no real baseline).
UAT: run the pipeline, compare dashboard cards with reports/overview.csv, ask "sales by region".
