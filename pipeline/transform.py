"""Bronze snapshots -> typed DuckDB tables -> Parquet and a CSV data mart."""

import csv
from datetime import timedelta

import duckdb

from .storage import SQL

TYPES = {
    "stations": "station_id station_name city status",
    "chargers": "charger_id station_id power_kw:INTEGER charger_type",
    "charging_ports": "port_id charger_id status",
    "charging_sessions": "session_id port_id start_time:TIMESTAMPTZ end_time:TIMESTAMPTZ energy_kwh:DECIMAL(16,3) status",
    "internal": "record_date:DATE station_id device_type energy_kwh:DECIMAL(16,3)",
    "meter": "event_id station_id meter_id timestamp:TIMESTAMPTZ meter_kwh:DECIMAL(16,3) voltage_v:INTEGER status",
}


def transform(folder, start, spark=False):
    bronze, silver, gold = (folder / layer for layer in ("bronze", "silver", "gold"))
    silver.mkdir(exist_ok=True)
    gold.mkdir(exist_ok=True)
    with duckdb.connect(config={"threads": 2}) as db:
        db.execute("SET TimeZone='UTC'")
        for key, value in [
            ("v_day", start.date()),
            ("v_start", start),
            ("v_end", start + timedelta(days=1)),
        ]:
            db.execute(f"SET VARIABLE {key} = ?", [value])
        if spark:
            from .spark_meter import rank_meter

            parts = folder / "spark-work"
            rank_meter(bronze / "meter.jsonl", parts)
            db.execute(
                "CREATE TABLE meter_rank AS SELECT * FROM read_parquet(?, hive_partitioning=false)",
                [str(parts / "*.parquet")],
            )
            db.execute(
                "CREATE VIEW raw_meter AS SELECT * EXCLUDE (rn, conflict) FROM meter_rank"
            )
        for name, schema in TYPES.items():
            if name == "meter" and spark:
                continue
            cols = {
                x.partition(":")[0]: x.partition(":")[2] or "VARCHAR"
                for x in schema.split()
            }
            if name == "meter":
                q = "read_json(?,format='newline_delimited',columns=" + str(cols) + ")"
                path = bronze / "meter.jsonl"
            else:
                path = bronze / f"{name}.csv"
                q = "read_csv(?,header=true,columns=" + str(cols) + ")"
                with path.open(encoding="utf-8-sig", newline="") as f:
                    if next(csv.reader(f), None) != list(cols):
                        raise ValueError(f"Unexpected columns in {path}")
            db.execute(f"CREATE TABLE raw_{name} AS SELECT * FROM {q}", [str(path)])
            checks = " OR ".join(f'"{col}" IS NULL' for col in cols)
            if db.execute(f"SELECT count(*) FROM raw_{name} WHERE {checks}").fetchone()[
                0
            ]:
                raise ValueError(f"Null field in {path}")
        for table, key in [
            ("stations", "station_id"),
            ("chargers", "charger_id"),
            ("charging_ports", "port_id"),
        ]:
            n, unique = db.execute(
                f"SELECT count(*), count(distinct {key}) FROM raw_{table}"
            ).fetchone()
            if not n or n != unique:
                raise ValueError(f"Missing or duplicate key in {table}")
        for child, parent, key in [
            ("chargers", "stations", "station_id"),
            ("charging_ports", "chargers", "charger_id"),
            ("charging_sessions", "charging_ports", "port_id"),
            ("internal", "stations", "station_id"),
            ("meter", "stations", "station_id"),
        ]:
            if db.execute(
                f"SELECT 1 FROM raw_{child} ANTI JOIN raw_{parent} USING({key}) LIMIT 1"
            ).fetchone():
                raise ValueError(f"Unknown {key} in {child}")
        script = (SQL / "transform.sql").read_text(encoding="utf-8")
        if spark:
            script = script[script.index("CREATE TEMP TABLE meter AS") :]
        db.execute(script)
        if spark:
            import shutil

            shutil.rmtree(parts)
        for table in ["meter", "sessions", "internal_load", "gold"]:
            path = (
                gold / "daily.parquet"
                if table == "gold"
                else silver / f"{table}.parquet"
            )
            db.execute(
                f"COPY {table} TO ? (FORMAT PARQUET, COMPRESSION ZSTD)", [str(path)]
            )
        db.execute(
            "COPY (SELECT * FROM meter_rank WHERE rn>1 OR conflict) TO ? (HEADER,FORMAT CSV)",
            [str(silver / "meter_review.csv")],
        )
        db.execute("COPY gold TO ? (HEADER,FORMAT CSV)", [str(gold / "report.csv")])
        cur = db.execute("SELECT * FROM gold ORDER BY station_id")
        columns = [c[0] for c in cur.description]
        return [dict(zip(columns, row)) for row in cur.fetchall()]
