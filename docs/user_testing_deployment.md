# User, testing and deployment guide
Install: `python -m venv .venv`, activate, `pip install -r requirements.txt`, `python run_all.py`, `streamlit run app/dashboard.py`.
Test: `python -m pytest -q` (after run_all). Last results: reports/test_report.txt.
Live demo: in a second terminal, `python -m src.stream --every 10`; the dashboard reloads every 10 s. Ctrl+C stops. Reset with run_all.
Deploy: `docker compose up --build`, or Streamlit Community Cloud with app/dashboard.py (first run builds the data).
Security: keep API keys in environment variables. The dashboard has no login, so never load real customer data into a public copy.
Troubleshooting: "no such table" means run_all has not run. Run commands from the project root.

UAT: (1) run_all finishes, (2) cards match reports/overview.csv, (3) "sales by region" returns 4 rows, (4) a new event raises the order count.
