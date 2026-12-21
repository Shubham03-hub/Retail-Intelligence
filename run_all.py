"""One command: generate, clean, load, analyse."""
import logging
from src import generate, pipeline, analytics
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
for step in (generate.main, pipeline.run, analytics.run):
    try: step()
    except Exception:
        logging.exception("Step failed: %s", step.__module__); raise SystemExit(1)
logging.info("Done")
