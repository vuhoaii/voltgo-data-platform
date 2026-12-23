"""Run VoltGo enrichment, dbt models and verified BI exports locally or in Docker."""

import argparse
import csv
import json
import os
import subprocess
import sys
import time
from datetime import date, timedelta
from urllib.request import Request, urlopen

from generate import BASE
from pipeline.storage import SQL, connect
from run import ROOT, write_outputs

OUT = ROOT / "output"
DBT = ROOT / "analytics"


def atomic(name, text):
    tmp = OUT / (name + ".part")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(OUT / name)


def build():
    with connect() as conn:
        conn.execute((SQL / "business_demo.sql").read_text(encoding="utf-8"))
    subprocess.run(
        ["dbt", "build", "--project-dir", str(DBT), "--profiles-dir", str(DBT)],
        env={**os.environ, "DBT_SEND_ANONYMOUS_USAGE_STATS": "false"},
        check=True,
        cwd=ROOT,
    )


def metrics(**values):
    values["last_update_seconds"] = int(time.time())
    atomic("metrics.prom", "".join(f"voltgo_{key} {v}\n" for key, v in values.items()))


def publish_marts(start, days):
    from psycopg.rows import dict_row

    end = start + timedelta(days=days)
    with connect() as conn, conn.cursor(row_factory=dict_row) as cur:
        for table in (
            "stg_energy",
            "payment_reconciliation",
            "network_daily",
            "station_economics",
            "review_queue",
        ):
            cur.execute(
                f"SELECT * FROM mart.{table} WHERE report_date>=%s AND report_date<%s ORDER BY 1,2,3",
                (start, end),
            )
            rows = cur.fetchall()
            cols = [d.name for d in cur.description]
            if table != "review_queue" and not rows:
                raise ValueError(f"No rows from {table}")
            temp = OUT / (table + ".part")
            with temp.open("w", newline="", encoding="utf-8-sig") as out:
                w = csv.DictWriter(out, fieldnames=cols)
                w.writeheader()
                w.writerows(rows)
            temp.replace(OUT / (table + ".csv"))
            if table == "stg_energy":
                report = [
                    {
                        k: r[k]
                        for k in (
                            "scenario",
                            "report_date",
                            "station_id",
                            "station_name",
                            "input_kwh",
                            "charging_kwh",
                            "internal_kwh",
                            "difference_kwh",
                            "difference_pct",
                            "alert_status",
                            "sessions",
                            "duplicates",
                            "missing_ticks",
                        )
                    }
                    for r in rows
                ]
            if table == "payment_reconciliation":
                pay = [r for r in rows if r["financial_status"] != "OK"]
    write_outputs(ROOT, report)
    from pipeline.finance import render

    render(OUT)
    from benchmark import main as benchmark

    benchmark()
    issues = [r for r in report if r["alert_status"] != "OK" or r["duplicates"]]
    atomic(
        "alerts.json",
        json.dumps(
            {"energy": issues, "payment": pay},
            indent=2,
            ensure_ascii=False,
            default=str,
        ),
    )
    alerts = sum(r["alert_status"] == "ALERT" for r in report)
    missing = sum(r["difference_kwh"] is None for r in report)
    metrics(
        success=1,
        station_days=len(report),
        energy_alerts=alerts,
        incomplete=missing,
        duplicate_events=sum(r["duplicates"] for r in report),
        payment_exceptions=len(pay),
    )
    print(
        f"Published {len(report)} energy records, {len(pay)} financial exceptions",
        flush=True,
    )
    # No messages are sent unless a user explicitly configures this opt-in.
    if os.getenv("VOLTGO_NOTIFY") == "1" and (issues or pay):
        token = os.environ["TELEGRAM_BOT_TOKEN"]
        payload = {
            "chat_id": os.environ["TELEGRAM_CHAT_ID"],
            "text": f"VoltGo DEMO {start} – {end - timedelta(days=1)} | {alerts} cảnh báo điện, {missing} dòng thiếu, {len(pay)} giao dịch cần kiểm tra.",
        }
        try:
            req = Request(
                "https://api.telegram.org/bot" + token + "/sendMessage",
                data=json.dumps(payload).encode(),
                headers={"Content-Type": "application/json"},
            )
            with urlopen(req, timeout=15) as response:
                if not json.load(response).get("ok"):
                    raise RuntimeError()
        except Exception:
            raise RuntimeError(
                "Telegram notification failed; check bot configuration"
            ) from None


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--date", type=date.fromisoformat, default=BASE)
    p.add_argument("--days", type=int, default=1)
    p.add_argument(
        "--step", choices=["all", "ingest", "model", "publish"], default="all"
    )
    p.add_argument("--no-s3", action="store_true")
    p.add_argument("--no-stream", action="store_true")
    p.add_argument("--no-spark", action="store_true")
    p.add_argument("--existing", action="store_true")
    args = p.parse_args()
    if args.days < 1:
        p.error("days must be positive")
    OUT.mkdir(exist_ok=True)
    try:
        if args.step in ("all", "ingest"):
            metrics(success=0)
            cmd = [
                sys.executable,
                "run.py",
                "--pg",
                "--date",
                str(args.date),
                "--days",
                str(args.days),
            ]
            if not args.no_stream:
                cmd.append("--stream")
            if not args.no_spark:
                cmd.append("--spark")
            if not args.no_s3:
                cmd.append("--s3")
            if args.existing:
                cmd.append("--existing")
            subprocess.run(cmd + ["--defer-report"], cwd=ROOT, check=True)
        if args.step in ("all", "model"):
            build()
        if args.step in ("all", "publish"):
            publish_marts(args.date, args.days)
    except Exception:
        metrics(success=-1)
        raise


if __name__ == "__main__":
    main()
