from types import SimpleNamespace as N
from streamlit.testing.v1 import AppTest
from src.llm_assistant import ask

def fake(text):
    return N(messages=N(create=lambda **k: N(content=[N(type="text", text=text)])))

def test_llm_restricted_to_approved():
    assert len(ask("q", fake("region"))[1]) == 4
    assert ask("q", fake("DROP TABLE fact_sales"))[0] is None

def test_dashboard_renders():
    at = AppTest.from_file("../app/dashboard.py", default_timeout=60).run()
    assert not at.exception and len(at.metric) == 6
