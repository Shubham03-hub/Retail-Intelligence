"""Seeded SYNTHETIC point-of-sale generator. No real customers or sales."""
import numpy as np, pandas as pd
from pathlib import Path
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
CATS = {"Grocery": (80, 600), "Electronics": (900, 15000), "Apparel": (300, 3000),
        "Home": (200, 5000), "Beauty": (100, 1500)}
REGIONS = ["West", "North", "South", "East"]

def main(n_orders=12000, seed=42):
    rng = np.random.default_rng(seed); RAW.mkdir(parents=True, exist_ok=True)
    prod = []
    for i in range(100):
        cat = list(CATS)[i % 5]; price = round(float(rng.uniform(*CATS[cat])), 2)
        prod.append((f"SKU{i:03}", cat, price, round(price * float(rng.uniform(.55, .8)), 2), int(rng.integers(0, 400))))
    prod = pd.DataFrame(prod, columns=["sku", "category", "list_price", "unit_cost", "stock_on_hand"])
    days = pd.date_range("2025-01-01", "2026-11-30")
    w = np.where(days.month.isin([10, 11, 12]), 1.6, 1.0) * np.linspace(1, 1.3, len(days))
    dates = rng.choice(days, n_orders, p=w / w.sum())
    loyalty = rng.pareto(1.5, 2500) + .2; loyalty /= loyalty.sum()
    cust = rng.choice(2500, n_orders, p=loyalty)
    pop = rng.pareto(1.2, 100) + .1; pop /= pop.sum()
    rows = []
    for i in range(n_orders):
        cid = "" if rng.random() < .05 else f"C{cust[i]:04}"
        region = REGIONS[cust[i] % 4]; d = pd.Timestamp(dates[i]).strftime("%Y-%m-%d")
        for j in rng.choice(100, int(rng.integers(1, 5)), replace=False, p=pop):
            p = prod.iloc[j]; q = int(rng.integers(1, 5))
            disc = float(rng.choice([0, .05, .1, .2], p=[.65, .15, .12, .08]))
            row = [f"O{i:06}", d, cid, region, p.sku, q, p.list_price, disc]
            rows.append(row)
            if rng.random() < .03:
                rows.append(["C" + row[0], d, cid, region, p.sku, -q, p.list_price, disc])
            if rng.random() < .005: rows.append(list(row))              # duplicate
            if rng.random() < .003: rows.append(row[:5] + [0] + row[6:])  # bad qty
    cols = ["order_id", "order_date", "customer_id", "region", "sku", "quantity", "unit_price", "discount"]
    s = pd.DataFrame(rows, columns=cols); s["is_synthetic"] = 1
    # stock follows recent demand: ~15% low, 70% healthy, 15% excess
    recent = s[(s.order_date > "2026-09-01") & (s.quantity > 0)].groupby("sku").quantity.sum() / 90
    band = rng.choice(3, len(prod), p=[.15, .7, .15])
    cover = np.select([band == 0, band == 1], [rng.uniform(2, 14, len(prod)), rng.uniform(20, 90, len(prod))], rng.uniform(125, 200, len(prod)))
    prod["stock_on_hand"] = np.ceil(prod.sku.map(recent).fillna(0) * cover).astype(int)
    s.to_csv(RAW / "sales.csv", index=False); prod.to_csv(RAW / "products.csv", index=False)
    print(f"Generated {len(s)} synthetic lines")

if __name__ == "__main__": main()
