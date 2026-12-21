import sqlite3, pandas as pd
from src.pipeline import clean, ROOT, DB
from src.assistant import answer

def test_cleaning_rules():
    base = dict(order_id="O1", order_date="2026-01-01", customer_id="", quantity=2, unit_price=10.0, discount=0.1)
    rows = [base, base, {**base, "quantity": 0}, {**base, "order_id": "CO1", "quantity": -1}, {**base, "quantity": -1}]
    ok, bad = clean(pd.DataFrame(rows))
    assert len(ok) == 2 and len(bad) == 3
    assert round(ok.net_sales.sum(), 2) == 9.0
    assert set(ok.customer_id) == {"UNKNOWN"}

def test_reconciliation():
    raw = pd.read_csv(ROOT / "data/raw/sales.csv")
    fact = pd.read_csv(ROOT / "data/processed/fact_sales.csv")
    bad = pd.read_csv(ROOT / "data/processed/exclusions_audit.csv")
    assert len(raw) == len(fact) + len(bad)
    with sqlite3.connect(DB) as con:
        total = con.execute("SELECT SUM(net_sales) FROM fact_sales").fetchone()[0]
    assert abs(total - fact.net_sales.sum()) < 0.01

def test_assistant():
    sql, res = answer("sales by region")
    assert "region" in sql and len(res) == 4
    assert answer("weather")[0] is None
