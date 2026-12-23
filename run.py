"""VoltGo daily pipeline. Chạy python run.py --help để xem các tham số."""

import argparse
import csv
import logging
import os
import shutil
import tempfile
from contextlib import nullcontext
from datetime import date, datetime, timedelta
from pathlib import Path

from generate import BASE, VN, generate
from pipeline.report import dashboard
from pipeline.storage import TABLES, connect, extract, mirror, publish
from pipeline.transform import transform

ROOT = Path(__file__).resolve().parent
logger = logging.getLogger("voltgo")


def process(
    root, day, scenario, conn=None, existing=False, s3=False, stream=False, spark=False
):
    partition = f"scenario={scenario}/date={day}"
    start = datetime.combine(day, datetime.min.time(), VN)
    src = root / "data" / f"{day}_{scenario}"
    if not existing:
        src = generate(day, scenario == "dirty", root / "data")
    if not src.is_dir():
        raise FileNotFoundError(src)
    dest = root / "lake" / partition
    dest.parent.mkdir(parents=True, exist_ok=True)
    logger.info("%s | %s | %s", day, scenario, "PostgreSQL" if conn else "CSV")
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        folder = Path(tmp)
        bronze = folder / "bronze"
        bronze.mkdir()
        if conn:
            extract(conn, src, bronze, start, seed=not existing)
        else:
            for table in TABLES:
                shutil.copyfile(src / "csms" / f"{table}.csv", bronze / f"{table}.csv")
        if stream:
            from pipeline.transport import relay, send_outbox

            if conn:
                send_outbox(conn)
            relay(src / "meter.jsonl", bronze / "meter.jsonl")
        else:
            shutil.copyfile(src / "meter.jsonl", bronze / "meter.jsonl")
        internal = src / f"internal_consumption_{day:%Y%m%d}.csv"
        if internal.is_file():
            shutil.copyfile(internal, bronze / "internal.csv")
        else:
            (bronze / "internal.csv").write_text(
                "record_date,station_id,device_type,energy_kwh\n", encoding="utf-8"
            )
            logger.warning("Missing file %s", internal)
        result = transform(folder, start, spark)
        if s3:
            logger.info("Uploaded to %s", mirror(folder, partition))
        if conn:
            publish(conn, day, scenario, result)
        dest.mkdir(exist_ok=True)
        for f in folder.glob("*/*"):
            target = dest / f.relative_to(folder)
            target.parent.mkdir(exist_ok=True)
            os.replace(f, target)
    logger.info(
        "%s", ", ".join(r["station_id"] + "=" + r["alert_status"] for r in result)
    )
    return [dict(scenario=scenario, **r) for r in result]


def write_outputs(root, result):
    out = root / "output"
    out.mkdir(exist_ok=True)
    for name, items in [
        ("report", result),
        ("review", [r for r in result if r["alert_status"] != "OK" or r["duplicates"]]),
    ]:
        temp = out / (name + ".tmp")
        with temp.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(result[0]))
            writer.writeheader()
            writer.writerows(items)
        temp.replace(out / (name + ".csv"))
    dashboard(result, out / "dashboard.html")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--date", type=date.fromisoformat, default=BASE)
    parser.add_argument("--days", type=int, default=1)
    parser.add_argument(
        "--scenario", choices=["clean", "dirty", "both"], default="both"
    )
    parser.add_argument(
        "--pg",
        action="store_true",
        help="Read CSMS and publish warehouse in PostgreSQL",
    )
    parser.add_argument(
        "--s3",
        action="store_true",
        help="Mirror day partitions to S3-compatible storage",
    )
    parser.add_argument(
        "--existing",
        action="store_true",
        help="Read available sources, no generation or CSMS writes",
    )
    parser.add_argument(
        "--yesterday", action="store_true", help="Process yesterday in UTC+7"
    )
    parser.add_argument(
        "--stream", action="store_true", help="Replay JSONL through MQTT and Kafka"
    )
    parser.add_argument(
        "--spark",
        action="store_true",
        help="Use Spark for meter ranking and conflict checks",
    )
    parser.add_argument(
        "--defer-report",
        action="store_true",
        help="Publish the dashboard only after dbt tests",
    )
    args = parser.parse_args()
    if args.days < 1:
        parser.error("--days must be positive")
    if args.s3 and not os.getenv("S3_ENDPOINT"):
        parser.error("Set S3_ENDPOINT for the local object store")
    (ROOT / "output").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(ROOT / "output" / "run.log", encoding="utf-8"),
        ],
    )
    first = datetime.now(VN).date() - timedelta(days=1) if args.yesterday else args.date
    scenarios = ["clean", "dirty"] if args.scenario == "both" else [args.scenario]
    results = []
    try:
        with connect() if args.pg else nullcontext() as conn:
            for offset in range(args.days):
                for variant in scenarios:
                    results.extend(
                        process(
                            ROOT,
                            first + timedelta(days=offset),
                            variant,
                            conn,
                            args.existing,
                            args.s3,
                            args.stream,
                            args.spark,
                        )
                    )
        if not args.defer_report:
            write_outputs(ROOT, results)
        logger.info("SUCCESS | %s rows processed", len(results))
    except Exception:
        logger.exception("FAILED | Check source files, services and output locks")
        raise


if __name__ == "__main__":
    main()
