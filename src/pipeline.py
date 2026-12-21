"""Clean, audit exclusions, load SQLite, export star-schema CSVs."""
import sqlite3, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "retail.db"

def clean(raw):
    d = raw.copy()
    reason = pd.Series("", index=d.index)
    def flag(mask, why): reason[mask & (reason == "")] = why
    flag(d.duplicated(), "duplicate")
    flag(pd.to_datetime(d.order_date, format="%Y-%m-%d", errors="coerce").isna(), "bad_date")
    flag(~(d.unit_price > 0), "bad_price")
    flag(~d.discount.between(0, 1), "bad_discount")
    ret = d.order_id.astype(str).str.startswith("C")
    flag((d.quantity == 0) | ((d.quantity < 0) != ret), "bad_quantity")
    ok = d[reason == ""].copy()
    ok["customer_id"] = ok.customer_id.fillna("").replace("", "UNKNOWN")
    ok["is_return"] = ret[ok.index].astype(int)
    ok["net_sales"] = ok.quantity * ok.unit_price * (1 - ok.discount)
    return ok, d[reason != ""].assign(reason=reason[reason != ""])

def run():
    ok, bad = clean(pd.read_csv(ROOT / "data/raw/sales.csv"))
    prod = pd.read_csv(ROOT / "data/raw/products.csv")
    ok = ok.merge(prod[["sku", "unit_cost"]], on="sku", validate="many_to_one")
    ok["margin"] = ok.net_sales - ok.quantity * ok.unit_cost
    out = ROOT / "data/processed"; out.mkdir(parents=True, exist_ok=True)
    bad.to_csv(out / "exclusions_audit.csv", index=False)
    dates = pd.DataFrame({"date": pd.date_range(ok.order_date.min(), ok.order_date.max())})
    dates["year"] = dates.date.dt.year; dates["month"] = dates.date.dt.strftime("%Y-%m")
    dates["date"] = dates.date.dt.strftime("%Y-%m-%d")
    cust = ok[["customer_id"]].drop_duplicates()
    tables = {"fact_sales": ok, "dim_product": prod, "dim_customer": cust, "dim_date": dates}
    with sqlite3.connect(DB) as con:
        for name, t in tables.items():
            t.to_sql(name, con, if_exists="replace", index=False)
            t.to_csv(out / f"{name}.csv", index=False)
    print(f"Loaded {len(ok)} lines, excluded {len(bad)}")

if __name__ == "__main__": run()
