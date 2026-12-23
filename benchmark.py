"""Actual on-disk sizes. The rank and previous columns make Parquet wider than JSON."""

import csv
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent


def main():
    rows = []
    with duckdb.connect() as db:
        for folder in sorted((ROOT / "lake").glob("scenario=clean/date=*")):
            raw = folder / "bronze/meter.jsonl"
            silver = folder / "silver/meter.parquet"
            count = db.execute(
                "select count(*) from read_parquet(?,hive_partitioning=false)",
                [str(silver)],
            ).fetchone()[0]
            a = raw.stat().st_size
            b = silver.stat().st_size
            rows.append((folder.name[5:], count, a, b, round(100 * (1 - b / a), 2)))
    if not rows:
        raise SystemExit("Run the clean scenario first")
    with (ROOT / "output/storage_benchmark.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            (
                "report_date",
                "readings",
                "raw_jsonl_bytes",
                "silver_parquet_bytes",
                "reduction_percent",
            )
        )
        w.writerows(rows)
    for row in rows:
        print(*row)


if __name__ == "__main__":
    main()
