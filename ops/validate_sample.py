"""Check the packaged 3-day sample outputs, independent of Docker and PostgreSQL."""

import argparse
import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--live", action="store_true", help="Validate the current 3-day output instead of the packaged snapshot")
args = parser.parse_args()
OUT = Path(__file__).resolve().parents[1] / ("output" if args.live else "docs/demo")


def read(file):
    with (OUT / file).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


day = "2026-12-21"
rows = read("report.csv")
assert len(rows) == 18
assert len({(r["report_date"], r["station_id"], r["scenario"]) for r in rows}) == 18
clean = [r for r in rows if r["scenario"] == "clean" and r["report_date"] == day]
assert [Decimal(r["difference_kwh"]) for r in clean] == [15, 10, 80]
assert [r["alert_status"] for r in clean] == ["OK", "OK", "ALERT"]
dirty = [r for r in rows if r["scenario"] == "dirty" and r["report_date"] == day]
assert [r["alert_status"] for r in dirty] == [
    "OK",
    "MISSING_BOUNDARY",
    "MISSING_INTERNAL",
]
p = read("payment_reconciliation.csv")
assert len(p) == 45
assert Counter(r["financial_status"] for r in p) == {
    "OK": 36,
    "INVOICE": 3,
    "BANK": 3,
    "PAYMENT": 3,
}
for r in p:
    assert Decimal(r["net_bill"]) == sum(
        Decimal(r[x])
        for x in ("collection_gap", "settlement_gap", "fee_vnd", "bank_vnd")
    )
print("PASS | 18 energy rows | 45 sessions | 9 payment exceptions")
