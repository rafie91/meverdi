"""Reviewed source-attributed weekly analysis and human translations."""
from pathlib import Path
import json
base=Path(__file__).resolve().parent
WEEKLY_SLUG="turkey-pistachio-market-week-52-2026"
WEEKLY_TEXT={lang:{WEEKLY_SLUG:entry} for lang,entry in json.loads((base/"turkey_weekly_text.json").read_text()).items()}
WEEKLY_REFS=json.loads((base/"turkey_weekly_sources.json").read_text())
WEEKLY_CHART=(base/"turkey_weekly_chart.svg").read_text()
