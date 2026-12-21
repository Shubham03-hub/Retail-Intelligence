"""Approved-metric assistant (keyword matching, no LLM). Shows the SQL behind every answer."""
import sys, sqlite3, pandas as pd
from src.analytics import queries, DB
APPROVED = {"repeat": "repeat_rate", "month": "monthly", "trend": "monthly", "categor": "category",
            "region": "region", "stock": "inventory_risk", "inventory": "inventory_risk",
            "sales": "overview", "return": "overview", "order": "overview", "margin": "overview"}

def answer(question):
    for key, name in APPROVED.items():
        if key in question.lower():
            sql = queries()[name]
            with sqlite3.connect(DB) as con: return sql, pd.read_sql(sql, con)
    return None, None

if __name__ == "__main__":
    sql, res = answer(" ".join(sys.argv[1:]))
    print("No approved metric matches." if sql is None else f"SQL:\n{sql}\n\n{res.head(20).to_string(index=False)}")
