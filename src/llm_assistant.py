"""LLM only picks an approved metric name; numbers always come from SQL."""
import os, sys, sqlite3, pandas as pd
from src.analytics import queries, DB
from src.assistant import answer

def ask(question, client=None):
    q = queries()
    if client is None:
        if not os.getenv("ANTHROPIC_API_KEY"): return answer(question)
        import anthropic; client = anthropic.Anthropic()
    msg = client.messages.create(model=os.getenv("LLM_MODEL", "claude-haiku-5-5"), max_tokens=1000,
        system=f"Reply with exactly one of these metric names, or NONE: {', '.join(q)}",
        messages=[{"role": "user", "content": question}])
    name = "".join(b.text for b in msg.content if b.type == "text").strip()
    if name not in q: return None, None
    with sqlite3.connect(DB) as con: return q[name], pd.read_sql(q[name], con)

if __name__ == "__main__":
    sql, res = ask(" ".join(sys.argv[1:]))
    print("No approved metric matches." if sql is None else f"{sql}\n{res.head(20)}")
