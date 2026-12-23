# Kiá»ƒm thá»­ vÃ  báº±ng chá»©ng

## Káº¿t quáº£ báº£n lab trÃªn Windows (23/12/2026)

| ThÃ nh pháº§n | Báº±ng chá»©ng ngÆ°á»i thá»±c hÃ nh Ä‘Ã£ cung cáº¥p |
|---|---|
| PostgreSQL | 45 dÃ²ng `csms.charging_sessions` |
| TÃ i chÃ­nh | 36 OK, 3 PAYMENT, 3 BANK, 3 INVOICE |
| MQTT â†’ Kafka â†’ Bronze | Log xÃ¡c nháº­n 25.923 báº£n tin/lÆ°á»£t |
| Spark local | MÃ£ cháº¡y thÃ nh cÃ´ng, bÃ¡o cÃ¡o 3 dÃ²ng cho ká»‹ch báº£n clean |
| dbt | PASS=19, WARN=0, ERROR=0 (5 models + 14 tests) |
| Full ba ngÃ y | 18 dÃ²ng Ä‘iá»‡n, 9 ngoáº¡i lá»‡ thanh toÃ¡n |
| Debezium | Connector RUNNING, task RUNNING, Ä‘á»c JSON snapshot op=r tá»« topic voltgo.wal.csms.charging_sessions |
| RustFS | Console: bucket voltgo-lab, 78 Ä‘á»‘i tÆ°á»£ng, 26,2 MiB |
| Prometheus | voltgo target UP (1/1) |
| Grafana | 6 chá»‰ sá»‘, tráº¡ng thÃ¡i thÃ nh cÃ´ng, 6 dÃ²ng láº§n cháº¡y má»™t ngÃ y, 1 vÆ°á»£t ngÆ°á»¡ng, 2 thiáº¿u dá»¯ liá»‡u, 1 sá»± kiá»‡n trÃ¹ng vÃ  3 ngoáº¡i lá»‡ tÃ i chÃ­nh |
| Airflow tÃ­ch há»£p | Láº§n cháº¡y 17:00:56 giá» Viá»‡t Nam ngÃ y 23/12, cáº£ 3 task xanh; log Spark, Uploaded to voltgo-lab, SUCCESS 6 rows vÃ  exit code 0 |

Báº£n archive GitHub bá»• sung hai báº£n vÃ¡ khá»Ÿi Ä‘á»™ng (stale PID, status 404 táº¡m thá»i), Ä‘á»•i image Object Storage sang RustFS, lÃ m sáº¡ch runtime vÃ  cáº­p nháº­t tÃ i liá»‡u. CÃ¡c báº£n vÃ¡ má»›i cáº§n Ä‘Æ°á»£c xÃ¡c nháº­n khi cháº¡y láº¡i Docker trÃªn mÃ¡y Windows; báº£ng trÃªn ghi láº¡i káº¿t quáº£ báº£n Ä‘Ã£ váº­n hÃ nh, khÃ´ng kháº³ng Ä‘á»‹nh toÃ n bá»™ báº£n archive má»›i Ä‘Ã£ cháº¡y Docker.

## Kiá»ƒm tra máº«u tÄ©nh

```powershell
python ops/validate_sample.py
```

Máº«u trong docs/demo pháº£i cÃ³ 18 dÃ²ng, 45 phiÃªn, 9 ngoáº¡i lá»‡; kiá»ƒm tra bridge tÃ i chÃ­nh vÃ  khÃ³a fact. DÃ¹ng thÃªm `--live` chá»‰ khi Ä‘Ã£ táº¡o láº¡i report Ä‘á»§ ba ngÃ y.

## Kiá»ƒm thá»­ tá»± Ä‘á»™ng vÃ  CI

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -v
docker compose -f compose.yaml -f compose.full.yaml -f compose.cdc.yaml config -q
```

Test local dÃ¹ng DuckDB; test PostgreSQL cáº§n DB lab riÃªng vÃ  biáº¿n VOLTGO_TEST_PG=1 (cÃ³ tÃ¡c Ä‘á»™ng lÃªn dá»¯ liá»‡u máº«u). CI táº¡i .github/workflows/pipeline.yml táº¡o database riÃªng Ä‘á»ƒ cháº¡y unit/integration tests, dbt vÃ  kiá»ƒm tra cáº¥u hÃ¬nh. ChÆ°a cÃ³ lÆ°á»£t CI trÃªn GitHub Ä‘Æ°á»£c xÃ¡c nháº­n.

## ChÆ°a cÃ³ báº±ng chá»©ng kiá»ƒm thá»­

- Debezium vá»›i Ä‘áº§y Ä‘á»§ INSERT/UPDATE/DELETE thá»±c táº¿ vÃ  consumer Ã¡p dá»¥ng thay Ä‘á»•i vÃ o mart.
- Máº¥t node, phá»¥c há»“i disaster, hiá»‡u nÄƒng táº£i lá»›n, HA, táº£i qua nhiá»u container/cluster.
- Káº¿t ná»‘i AWS hoáº·c cloud, Power BI Desktop, thÃ´ng bÃ¡o Telegram.
- Báº£o máº­t production, IAM nhiá»u ngÆ°á»i dÃ¹ng, dá»¯ liá»‡u tháº­t vÃ  sai lá»‡ch tháº­t.

KhÃ´ng dÃ¹ng cÃ¡c sá»‘ demo lÃ m sá»‘ liá»‡u kinh doanh doanh nghiá»‡p tháº­t.

## Kiá»ƒm thá»­ láº¡i báº£n GitHub-ready

Báº£n mÃ£ nguá»“n nÃ y Ä‘Æ°á»£c cháº¡y trong mÃ´i trÆ°á»ng kiá»ƒm thá»­ riÃªng vá»›i PostgreSQL vÃ  Python 3.12:

- 11/11 unit/integration tests PASS, trong Ä‘Ã³ cÃ³ hai test mÃ´ phá»ng tÃ¬nh huá»‘ng Debezium status 404 rá»“i RUNNING vÃ  task FAILED.
- `full.py --date 2026-12-21 --days 3 --no-spark --no-stream --no-s3`: thÃ nh cÃ´ng; 5 model + 14 dbt tests PASS, xuáº¥t 18 dÃ²ng Ä‘iá»‡n vÃ  9 ngoáº¡i lá»‡ tÃ i chÃ­nh.
- `ops/validate_sample.py` vÃ  `ops/validate_sample.py --live`: PASS.
- Kiá»ƒm tra cÃº phÃ¡p Bash, Python vÃ  Ä‘á»c YAML ba file Compose: PASS. Kiá»ƒm tra Git index loáº¡i bá» data/lake/output/.env vÃ  cache: PASS.

Láº§n kiá»ƒm thá»­ láº¡i nÃ y khÃ´ng dÃ¹ng Docker daemon, nÃªn chÆ°a xÃ¡c nháº­n toÃ n bá»™ Docker stack cá»§a archive má»›i. CÃ¡c mÃ n hÃ¬nh vÃ  log Docker trÃªn Windows Ä‘Æ°á»£c ghi nháº­n á»Ÿ báº£ng Ä‘áº§u, tá»« láº§n cháº¡y Ä‘Ã£ thÃ nh cÃ´ng trÆ°á»›c Ä‘Ã³. CI GitHub chÆ°a Ä‘Æ°á»£c kÃ­ch hoáº¡t.

