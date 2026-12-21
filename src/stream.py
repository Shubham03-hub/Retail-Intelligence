"""Simulated live feed: append synthetic orders, revalidate, reload. Ctrl+C stops."""
import argparse, random, time
import pandas as pd
from src.pipeline import ROOT, run

def event():
    p = pd.read_csv(ROOT / "data/raw/products.csv").sample(1).iloc[0]
    now = pd.Timestamp.now(); c = random.randrange(2500)
    return dict(order_id=f"L{time.time_ns()}", order_date=now.strftime("%Y-%m-%d"),
                customer_id=f"C{c:04}", region=["West","North","South","East"][c % 4],
                sku=p.sku, quantity=random.randint(1, 4), unit_price=p.list_price, discount=0, is_synthetic=1)

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--every", type=float, default=10); a.add_argument("--count", type=int, default=0)
    args = a.parse_args(); n = 0
    while not args.count or n < args.count:
        pd.DataFrame([event()]).to_csv(ROOT / "data/raw/sales.csv", mode="a", header=False, index=False)
        run(); n += 1; time.sleep(args.every)
