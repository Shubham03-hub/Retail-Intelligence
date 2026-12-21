"""Run the SQL, RFM clustering, basket pairs and write the decision memo."""
import re, sqlite3, itertools, collections
import numpy as np, pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from src.pipeline import ROOT, DB

def queries():
    text = (ROOT / "sql/kpis.sql").read_text()
    return dict((n, q.strip()) for n, q in re.findall(r"-- name: (\w+)\n(.*?);", text, re.S))

def run():
    con = sqlite3.connect(DB); rep = ROOT / "reports"
    r = {n: pd.read_sql(q, con) for n, q in queries().items()}
    for n, t in r.items(): t.to_csv(rep / f"{n}.csv", index=False)
    s = pd.read_sql("SELECT * FROM fact_sales WHERE is_return=0", con, parse_dates=["order_date"])
    end = s.order_date.max()
    rfm = s[s.customer_id != "UNKNOWN"].groupby("customer_id").agg(
        recency=("order_date", lambda x: (end - x.max()).days),
        frequency=("order_id", "nunique"), monetary=("net_sales", "sum"))
    X = StandardScaler().fit_transform(np.log1p(rfm))
    rfm["segment"] = KMeans(4, n_init=10, random_state=42).fit_predict(X)
    sil = silhouette_score(X, rfm.segment)
    prof = rfm.groupby("segment").mean().round(1); prof["customers"] = rfm.segment.value_counts()
    rfm.to_csv(rep / "rfm_customers.csv"); prof.to_csv(rep / "rfm_profile.csv")
    pairs = collections.Counter()
    for items in s.groupby("order_id").sku.apply(set):
        pairs.update(itertools.combinations(sorted(items), 2))
    pd.DataFrame([(a, b, c) for (a, b), c in pairs.most_common(20)],
                 columns=["sku_a", "sku_b", "orders_together"]).to_csv(rep / "basket_pairs.csv", index=False)
    o, c, g = r["overview"].iloc[0], r["category"], r["region"]
    inv = r["inventory_risk"].status.value_counts()
    memo = f"""# Decision memo (SYNTHETIC DATA)
## Findings
- Net sales INR {o.net_sales:,.0f}; {int(o.orders):,} orders; AOV INR {o.aov:,.0f}.
- {c.category[0]} leads with {c.share_pct[0]}% of net sales at {c.margin_pct[0]}% margin.
- Top region: {g.region[0]}. Return rate {o.return_rate:.1%}; repeat rate {r['repeat_rate'].iloc[0, 0]:.1%}.
- Inventory: {inv.get('stockout risk', 0)} SKUs at stockout risk, {inv.get('overstock', 0)} overstocked.
- RFM silhouette: {sil:.2f} (check segment profiles before acting).
## Proposed tests
- A/B test a 10% offer against no offer for lapsed customers; measure margin, not only sales.
- Reorder stockout-risk SKUs first; pause replenishment of overstock and review after 30 days.
## Limitations
Data is generated, so patterns reflect generator assumptions and say nothing about a real business.
"""
    (rep / "decision_memo.md").write_text(memo); print(memo)

if __name__ == "__main__": run()
