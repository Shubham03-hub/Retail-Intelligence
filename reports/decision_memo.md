# Decision memo (SYNTHETIC DATA)
## Findings
- Net sales INR 248,886,401; 12,000 orders; AOV INR 21,355.
- Electronics leads with 76.5% of net sales at 34.9% margin.
- Top region: West. Return rate 3.1%; repeat rate 70.2%.
- Inventory: 14 SKUs at stockout risk, 13 overstocked.
- RFM silhouette: 0.33 (check segment profiles before acting).
## Proposed tests
- A/B test a 10% offer against no offer for lapsed customers; measure margin, not only sales.
- Reorder stockout-risk SKUs first; pause replenishment of overstock and review after 30 days.
## Limitations
Data is generated, so patterns reflect generator assumptions and say nothing about a real business.
