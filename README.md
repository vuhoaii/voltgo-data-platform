# VoltGo | EV Charging Data Platform

**Data Engineering portfolio project · Energy & payment reconciliation**

VoltGo is a local, reproducible data platform for an imaginary EV charging network in Hanoi. It combines simulated IoT telemetry, charging session data, station operating records, invoices and payment settlements to detect unexplained energy differences and financial exceptions.

Dự án dùng dữ liệu giả lập, không kết nối trạm sạc thật. Mục tiêu: xây dựng pipeline đối soát hằng ngày có thể chạy lại, kiểm tra dữ liệu thiếu/trùng, truy vết chênh lệch và xuất báo cáo nghiệp vụ.

## Business problem

- **Energy:** where does the difference between purchased electricity, vehicle charging energy and internal consumption go?
- **Finance:** do energy-based invoices, successful payments, refunds, fees and bank settlements agree?
- **Reliability:** can the pipeline distinguish a real difference from a missing measurement, duplicate event or invalid session?

## Architecture

```mermaid
flowchart TD
  G[Python synthetic generator] --> M[Meter JSONL]
  G --> F[Internal consumption CSV]
  G --> P[(PostgreSQL CSMS)]
  M --> Q[MQTT / Mosquitto]
  Q --> K[Kafka: meter topic]
  K --> B[Bronze - raw extracts]
  F --> B
  P -->|Daily source snapshot| B
  P -->|Transactional outbox| O[Kafka: sessions topic]
  P -->|Logical WAL / optional Debezium| W[Kafka: WAL topic]
  B --> S[PySpark dedup + DuckDB / SQL]
  S --> L[Silver - quality checks and Parquet]
  L --> H[Gold - daily aggregates]
  B --> R[(RustFS S3 mirror)]
  L --> R
  H --> R
  H --> D[(PostgreSQL DW)]
  P --> T[Simulated invoices / payments / settlements]
  D --> DBT[dbt models and tests]
  T --> DBT
  P --> DBT
  DBT --> E[CSV + HTML reports + metrics]
  E --> PR[Prometheus]
  PR --> GR[Grafana]
  A[Airflow: daily orchestration] -.-> B
  A -.-> DBT
  A -.-> E
```

The CDC topics are independent change feeds, **not** the source consumed by the reconciliation calculation. Reports use database snapshots. Kafka replays bounded daily batches of synthetic meter readings; Spark runs in local mode, not on a distributed cluster. The lake is processed locally and mirrored into S3-compatible RustFS.

## Results

| Measurement | Three-day demo (21–23 Dec 2026) |
|---|---:|
| Stations | 3 |
| Unique charging sessions | 45 |
| Meter events per day per scenario | 25,923 |
| Reconciliation records (3 stations × 3 days × 2 scenarios) | 18 |
| Payment reconciliation | 36 OK, 3 INVOICE, 3 PAYMENT, 3 BANK |
| dbt build | 5 models + 14 data tests passed |
| Object storage observed in Windows demo | 78 objects, 26.2 MiB |
| Sample JSONL → Parquet size reduction | approximately 97.5% |

Example (clean data, 21 Dec; kWh):

| Station | Grid input | EV charging | Internal use | Unexplained | Status |
|---|---:|---:|---:|---:|---|
| Hà Đông | 500 | 450 | 35 | 15 (3%) | OK |
| Cầu Giấy | 200 | 170 | 20 | 10 (5%) | OK |
| Thanh Xuân | 300 | 200 | 20 | 80 (26.67%) | ALERT |

The lab flags differences **above** 5%, not equal to 5%. A difference is a signal for investigation, not proof of energy theft. Missing readings produce explicit quality statuses rather than invented consumption values.

### Demo outputs

Download or open locally from [docs/demo](docs/demo):

- [Energy reconciliation dashboard (HTML)](docs/demo/dashboard.html)
- [Payment reconciliation dashboard (HTML)](docs/demo/finance.html)
- [Three-day energy report (CSV)](docs/demo/report.csv)
- [Payment reconciliation detail (CSV)](docs/demo/payment_reconciliation.csv)
- [Storage benchmark (CSV)](docs/demo/storage_benchmark.csv)

These small, static artifacts are generated from the synthetic sample. They do not depend on a running database. For updated outputs, run the pipeline.

## Quick start (Windows PowerShell)

Requirements: Docker Desktop with Linux containers, Internet for initial pulls, sufficient disk and memory. Spark, Kafka Connect and Airflow together can be heavy; start in stages. The demo was previously run on a Windows/WSL2 host with about 5.6 GiB available to Docker. Aim for more headroom if possible.

In the directory containing `compose.yaml`:

```powershell
docker compose -f compose.yaml -f compose.full.yaml config -q
docker compose -f compose.yaml -f compose.full.yaml up -d db minio mqtt kafka
docker compose -f compose.yaml -f compose.full.yaml ps
docker compose -f compose.yaml -f compose.full.yaml build full
docker compose -f compose.yaml -f compose.full.yaml run --rm full
Start-Process .\output\dashboard.html
Start-Process .\output\finance.html
```

The service is still named `minio` for compatibility, but the deployed image is **RustFS 1.1.0** from GHCR. It uses S3 API port 19000 and console port 19001. The previous MinIO image could not be pulled in the Windows demo.

For a lighter run, skip Spark (DuckDB is used instead):

```powershell
docker compose -f compose.yaml -f compose.full.yaml run --rm full python full.py --days 3 --no-spark
```

If RustFS is temporarily unavailable, start only db, kafka and mqtt, build full, then use:

```powershell
docker compose -f compose.yaml -f compose.full.yaml run --rm --no-deps full python full.py --days 3 --no-s3 --no-spark
```

A local lake remains available. For a Docker-free energy-only run, see [lightweight mode](docs/CHAY_NHE.md).

### Orchestration and observability

```powershell
docker compose -f compose.yaml -f compose.full.yaml up -d --build airflow metrics prometheus grafana
```

Open Airflow, trigger `voltgo_daily`, and check three green tasks:

1. `replay_and_reconcile`
2. `build_and_test_marts`
3. `publish_reports`

The DAG is scheduled at 07:00 Vietnam time and processes the previous day relative to the end of its data interval. The reports reflect the latest run, so a daily run produces six energy reconciliation records rather than the three-day sample's 18.

### Optional WAL CDC

```powershell
docker compose -f compose.yaml -f compose.full.yaml -f compose.cdc.yaml up -d connect
docker compose -f compose.yaml -f compose.full.yaml -f compose.cdc.yaml run --rm --no-deps full python ops/register_debezium.py
docker compose -f compose.yaml -f compose.full.yaml exec kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server kafka:9092 --topic voltgo.wal.csms.charging_sessions --from-beginning --max-messages 1 --timeout-ms 15000
```

### Local services

| Service | URL / connection |
|---|---|
| PostgreSQL | 127.0.0.1:55433, database `voltgo` |
| RustFS console | http://localhost:19001 |
| Airflow | http://localhost:18081 |
| Prometheus | http://localhost:19090/targets |
| Grafana | http://localhost:13000/d/voltgo-ops |

See [.env.example](.env.example) and [operations guide](docs/VAN_HANH.md) for local-only demo credentials and troubleshooting. PostgreSQL, Airflow and Grafana use the username `voltgo`; RustFS uses `voltgolab`. Customize passwords in a private `.env` before creating fresh volumes. Never publish real credentials or expose this lab to the Internet.

Stop services without deleting volumes:

```powershell
docker compose -f compose.yaml -f compose.full.yaml -f compose.cdc.yaml stop
```

## Repository structure

| Path | Purpose |
|---|---|
| `generate.py`, `run.py`, `full.py` | Synthetic source, ETL, dbt and publication entry points |
| `pipeline/` | Source extraction, transport, transformations, reports |
| `sql/` | CSMS, outbox, warehouse, demo finance and transformation SQL |
| `analytics/` | 5 dbt models and 14 data tests |
| `dags/` | Airflow DAG |
| `ops/` | CDC setup, metric exporter, monitoring configuration |
| `tests/` | Unit and PostgreSQL integration tests |
| `.github/workflows/` | CI smoke tests (runs after push) |
| `docs/` | Business rules, data dictionary, architecture, runbook, static demo |
| `powerbi/` | Power Query / DAX / theme templates; no PBIX file |

Runtime `data/`, `lake/`, `output/`, `.env`, caches and build logs are excluded from Git. The sample demo is intentionally tracked under `docs/demo/`. First run creates runtime folders.

## Validation and documentation

```powershell
python ops/validate_sample.py
python -m pip install -r requirements.txt
python -m unittest discover -v
```

The PostgreSQL-specific tests require a dedicated lab database and `VOLTGO_TEST_PG=1` (they modify sample records). To validate freshly generated three-day reports, use `python ops/validate_sample.py --live`.

- [Architecture and data flow](docs/KIEN_TRUC.md)
- [Data dictionary and business rules](docs/DU_LIEU.md)
- [Verification evidence and limitations](docs/KIEM_THU.md)
- [Operations and troubleshooting](docs/VAN_HANH.md)
- [GitHub publishing checklist](docs/GITHUB.md)

## Scope and limitations

Local educational demonstration, not production. No actual energy meters, customers, banks or cloud resources are connected. The financial records are simulated from CSMS sessions. Initial Debezium snapshot and topic delivery were verified; a full WAL INSERT/UPDATE/DELETE lifecycle and downstream CDC consumption have not been demonstrated. Airflow uses SQLite/SequentialExecutor for the lab. Kafka is single-node, the data lake and database are not updated atomically across systems, and stress testing, HA, comprehensive access control and cloud deployment remain future work. The GitHub CI workflow is provided but has not yet run on GitHub.

The code includes two HTML dashboards. Power BI files are templates, not a finished Power BI report. Telegram alerts are off by default.
