import csv
import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

import duckdb

from generate import BASE, TICKS, VN, generate, meter_events
from run import process, write_outputs
from schedule_daily import next_run


class PipelineTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_clean_threshold_and_outputs(self):
        report = process(self.root, BASE, "clean")
        a, b, c = report
        self.assertEqual(
            [
                a[k]
                for k in ("input_kwh", "charging_kwh", "internal_kwh", "difference_kwh")
            ],
            [500, 450, 35, 15],
        )
        self.assertEqual(b["difference_pct"], 5)
        self.assertEqual(b["alert_status"], "OK")
        self.assertEqual(c["alert_status"], "ALERT")
        self.assertEqual(c["difference_pct"], 26.67)
        write_outputs(self.root, report)
        path = self.root / "output"
        self.assertIn(
            "Thanh Xuân", (path / "dashboard.html").read_text(encoding="utf8")
        )
        with (path / "review.csv").open(encoding="utf-8-sig") as f:
            self.assertEqual([r["station_id"] for r in csv.DictReader(f)], ["ST003"])
        parquet = next(self.root.rglob("daily.parquet"))
        with duckdb.connect() as db:
            self.assertEqual(
                db.execute(
                    "SELECT sum(difference_kwh) FROM read_parquet(?)", [str(parquet)]
                ).fetchone()[0],
                105,
            )

    def test_missing_data_and_rerun_after_correction(self):
        a, b, c = process(self.root, BASE, "dirty")
        self.assertEqual((a["duplicates"], a["difference_pct"]), (1, 3))
        self.assertEqual(
            (b["missing_ticks"], b["alert_status"]), (1, "MISSING_BOUNDARY")
        )
        self.assertEqual(
            (c["internal_kwh"], c["difference_pct"], c["alert_status"]),
            (None, None, "MISSING_INTERNAL"),
        )
        src = generate(BASE, root=self.root / "data")
        file = next(src.glob("internal*.csv"))
        (self.root / "data" / f"{BASE}_dirty" / file.name).write_bytes(
            file.read_bytes()
        )
        result = process(self.root, BASE, "dirty", existing=True)
        self.assertEqual(result[2]["alert_status"], "ALERT")
        self.assertEqual(len(list(self.root.rglob("daily.parquet"))), 1)

    def test_missing_tick_reset_and_no_sessions(self):
        src = generate(BASE, root=self.root / "data")
        f = src / "meter.jsonl"
        lines = f.read_text().splitlines()
        bad = json.loads(lines[300])
        bad["meter_kwh"] = 0
        lines[300] = json.dumps(bad)
        del lines[301]
        f.write_text("\n".join(lines) + "\n")
        f = src / "csms" / "charging_sessions.csv"
        f.write_text(
            "\n".join(r for r in f.read_text().splitlines() if "ST003" not in r) + "\n"
        )
        result = process(self.root, BASE, "clean", existing=True)
        self.assertEqual(
            [r["alert_status"] for r in result],
            ["CHECK_METER", "MISSING_TICKS", "CHECK_SESSIONS"],
        )

    def test_incomplete_internal_and_negative(self):
        src = generate(BASE, root=self.root / "data")
        file = next(src.glob("internal*.csv"))
        lines = file.read_text().splitlines()
        lines[1] = lines[1].replace(",15", ",75")
        del lines[5]
        file.write_text("\n".join(lines) + "\n")
        result = process(self.root, BASE, "clean", existing=True)
        self.assertEqual(result[0]["alert_status"], "NEGATIVE")
        self.assertEqual(result[1]["alert_status"], "MISSING_INTERNAL")

    def test_midnight(self):
        for i in range(9):
            day = BASE + timedelta(days=i)
            tomorrow = meter_events(day + timedelta(days=1))
            self.assertEqual(
                list(meter_events(day, first_tick=TICKS)),
                [next(tomorrow) for _ in range(3)],
            )

    def test_schedule(self):
        day = datetime(2026, 12, 21, 7, tzinfo=VN)
        self.assertEqual(next_run(day - timedelta(minutes=2)), day)
        self.assertEqual(next_run(day), day + timedelta(days=1))

    @unittest.skipUnless(
        os.environ.get("VOLTGO_TEST_PG") == "1", "Needs a dedicated PostgreSQL lab DB"
    )
    def test_postgres(self):
        from pipeline.storage import connect

        with connect() as conn:
            process(self.root, BASE, "clean", conn)
            process(self.root, BASE, "dirty", conn)
            process(self.root, BASE, "clean", conn)
            with conn.transaction(), conn.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM dw.daily_report WHERE report_date=%s", (BASE,)
                )
                self.assertEqual(cur.fetchone()[0], 6)
                cur.execute(
                    "UPDATE csms.charging_sessions SET energy_kwh=90 WHERE session_id='SES-20261221-ST001-1'"
                )
            result = process(self.root, BASE, "clean", conn, existing=True)
            self.assertEqual(result[0]["charging_kwh"], 440)
            process(self.root, BASE, "clean", conn)
