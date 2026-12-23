"""Spark local[2] processes high-volume meter events, DuckDB joins small daily tables."""

from pathlib import Path


def rank_meter(source: Path, dest: Path):
    from pyspark.sql import SparkSession
    from pyspark.sql import functions as F
    from pyspark.sql.window import Window

    spark = (
        SparkSession.builder.master("local[2]")
        .appName("VoltGo meter quality")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", "4")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.driver.memory", "1g")
        .config("spark.sql.parquet.outputTimestampType", "TIMESTAMP_MICROS")
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    schema = "event_id STRING, station_id STRING, meter_id STRING, timestamp TIMESTAMP, meter_kwh DECIMAL(16,3), voltage_v INT, status STRING"
    frame = (
        spark.read.schema(schema)
        .option("mode", "FAILFAST")
        .json(source.resolve().as_posix())
    )
    if (
        frame.where(" OR ".join(f"`{c}` is null" for c in frame.columns))
        .limit(1)
        .count()
    ):
        raise ValueError("Incomplete MQTT record")
    keys = Window.partitionBy("event_id")
    payload = F.struct("station_id", "meter_id", "timestamp", "meter_kwh")
    checked = frame.withColumn(
        "rn", F.row_number().over(keys.orderBy("timestamp", "meter_kwh"))
    ).withColumn("conflict", F.min(payload).over(keys) != F.max(payload).over(keys))
    path = dest.resolve().as_posix()
    checked.write.mode("overwrite").option("compression", "zstd").parquet(path)
