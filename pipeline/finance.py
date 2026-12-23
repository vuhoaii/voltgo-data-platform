"""Render an offline Vietnamese financial reconciliation dashboard from the dbt export."""

import csv
import json
from pathlib import Path


def render(folder):
    with (folder / "payment_reconciliation.csv").open(
        encoding="utf-8-sig", newline=""
    ) as f:
        records = list(csv.DictReader(f))
    payload = json.dumps(records, ensure_ascii=False).replace("<", r"\u003c")
    template = Path(__file__).with_name("finance.html").read_text(encoding="utf-8")
    draft = folder / "finance.tmp"
    draft.write_text(template.replace("/*FINANCE*/", payload), encoding="utf-8")
    draft.replace(folder / "finance.html")
