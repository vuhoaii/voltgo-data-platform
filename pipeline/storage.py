"""Read one operating day from PostgreSQL and publish the daily warehouse."""

import os
from datetime import timedelta
from pathlib import Path

SQL = Path(__file__).resolve().parents[1] / "sql"
TABLES = {
    "stations": "station_id station_name city status",
    "chargers": "charger_id station_id power_kw charger_type",
    "charging_ports": "port_id charger_id status",
    "charging_sessions": "session_id port_id start_time end_time energy_kwh status",
}


def connect():
    import psycopg

    return psycopg.connect(connect_timeout=10, options="-c timezone=Asia/Ho_Chi_Minh")


def extract(conn, source, bronze, start, seed):
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
        if seed:
            cur.execute((SQL / "source.sql").read_text(encoding="utf-8"))
            cur.execute((SQL / "cdc.sql").read_text(encoding="utf-8"))
        for table, fields in TABLES.items():
            key, *attrs = fields.split()
            cols = ",".join(fields.split())
            if seed:
                # Only simulated sources are staged. --existing never seeds CSMS.
                cur.execute(f"CREATE TEMP TABLE stg (LIKE csms.{table}) ON COMMIT DROP")
                with cur.copy("COPY stg FROM STDIN WITH (FORMAT CSV, HEADER)") as pipe:
                    pipe.write((source / "csms" / f"{table}.csv").read_bytes())
                changes = ",".join(f"{x}=excluded.{x}" for x in attrs)
                cur.execute(
                    f"INSERT INTO csms.{table} SELECT * FROM stg "
                    f"ON CONFLICT ({key}) DO UPDATE SET {changes}"
                )
                cur.execute("DROP TABLE pg_temp.stg")
            query = f"SELECT {cols} FROM csms.{table}"
            params = None
            if table == "charging_sessions":
                query += " WHERE end_time > %s AND start_time < %s"
                params = (start, start + timedelta(days=1))
            query += f" ORDER BY {key}"
            with (
                cur.copy(
                    f"COPY ({query}) TO STDOUT WITH (FORMAT CSV, HEADER)", params
                ) as pipe,
                (bronze / f"{table}.csv").open("wb") as out,
            ):
                for block in pipe:
                    out.write(block)


def publish(conn, day, scenario, result):
    with conn.transaction(), conn.cursor() as cur:
        cur.execute((SQL / "warehouse.sql").read_text(encoding="utf-8"))
        cur.execute(
            "INSERT INTO dw.dim_date VALUES (%s) ON CONFLICT DO NOTHING", (day,)
        )
        cur.execute("""INSERT INTO dw.dim_station SELECT station_id,station_name,city FROM csms.stations
            ON CONFLICT(station_id) DO UPDATE SET station_name=excluded.station_name,city=excluded.city""")
        # Replace this single partition inside a transaction, including removed stations.
        cur.execute(
            "DELETE FROM dw.fact_daily_energy WHERE report_date=%s AND scenario=%s",
            (day, scenario),
        )
        cur.executemany(
            """INSERT INTO dw.fact_daily_energy
            (report_date, station_id, scenario, input_kwh, charging_kwh, internal_kwh, difference_kwh,
             difference_pct, alert_status, sessions, duplicates, missing_ticks)
             VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            [
                (
                    day,
                    r["station_id"],
                    scenario,
                    r["input_kwh"],
                    r["charging_kwh"],
                    r["internal_kwh"],
                    r["difference_kwh"],
                    r["difference_pct"],
                    r["alert_status"],
                    r["sessions"],
                    r["duplicates"],
                    r["missing_ticks"],
                )
                for r in result
            ],
        )


def mirror(folder, partition):
    import boto3
    from botocore.config import Config

    s3 = boto3.client(
        "s3",
        region_name="us-east-1",
        endpoint_url=os.environ.get("S3_ENDPOINT"),
        config=Config(s3={"addressing_style": "path"}, retries={"max_attempts": 5}),
    )
    bucket = os.getenv("S3_BUCKET", "voltgo-lab")
    try:
        s3.head_bucket(Bucket=bucket)
    except s3.exceptions.ClientError as err:
        if err.response["ResponseMetadata"]["HTTPStatusCode"] != 404:
            raise
        s3.create_bucket(Bucket=bucket)
    for file in sorted(folder.rglob("*")):
        if file.is_file():
            key = f"{partition}/{file.relative_to(folder).as_posix()}"
            s3.upload_file(str(file), bucket, key)
    return bucket
