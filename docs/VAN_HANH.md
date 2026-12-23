# Váº­n hÃ nh VoltGo

## 1. Äiá»u phá»‘i

scripts/windows/CHAY_FULL.cmd táº¡o bÃ¡o cÃ¡o máº«u ba ngÃ y. scripts/windows/BAT_DIEU_PHOI.cmd dÃ nh cho bÆ°á»›c sau Ä‘Ã³. Airflow sá»­ dá»¥ng SQLite vÃ  SequentialExecutor trong lab. DAG voltgo_daily cÃ³ 3 tÃ¡c vá»¥ ná»‘i tiáº¿p. replay_and_reconcile phÃ¡t láº¡i cáº£m biáº¿n, xá»­ lÃ½ Ä‘á»‘i soÃ¡t vÃ  ghi kho. build_and_test_marts sinh dá»¯ liá»‡u tÃ i chÃ­nh vÃ  cháº¡y dbt. publish_reports Ä‘á»c mart sau khi kiá»ƒm thá»­ qua, ghi hai bÃ¡o cÃ¡o vÃ  metrics. Theo lá»‹ch 07h Viá»‡t Nam, ngÃ y xá»­ lÃ½ lÃ  ngÃ y trÆ°á»›c má»‘c káº¿t thÃºc khoáº£ng lá»‹ch. TÃ¡c vá»¥ lá»—i thá»­ láº¡i hai láº§n, cÃ¡ch nhau má»™t phÃºt. DAG táº¯t catchup nÃªn cáº§n cháº¡y bÃ¹ thá»§ cÃ´ng khi muá»‘n bá»• sung ngÃ y cÅ©.

KhÃ´ng cháº¡y song song CHAY_FULL, lá»‹ch Airflow vÃ  schedule_daily.py trÃªn cÃ¹ng thÆ° má»¥c. schedule_daily.py chá»‰ lÃ  phÆ°Æ¡ng Ã¡n thay tháº¿ nháº¹ cho pháº§n Ä‘iá»‡n nÄƒng. Sau khi báº­t Airflow, táº¡m dá»«ng DAG trÆ°á»›c khi thay Ä‘á»•i cÃ¡c tá»‡p máº«u. ThÆ° má»¥c output pháº£n Ã¡nh láº§n xuáº¥t gáº§n nháº¥t, dá»¯ liá»‡u lá»‹ch sá»­ váº«n náº±m trong PostgreSQL vÃ  lake. File run.log ghi bÆ°á»›c náº¡p. Log dbt hiá»‡n trÃªn terminal vÃ  Airflow.

## 2. Kiá»ƒm tra dá»‹ch vá»¥

```powershell
docker compose -f compose.yaml -f compose.full.yaml ps
docker compose -f compose.yaml -f compose.full.yaml logs --tail 60 kafka minio mqtt airflow
docker compose exec db psql -U voltgo -d voltgo -c "select * from mart.network_daily order by 1,2"
docker compose exec db psql -U voltgo -d voltgo -c "select financial_status,count(*) from mart.payment_reconciliation group by 1"
docker compose -f compose.yaml -f compose.full.yaml exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:9092 --list
```

Grafana cÃ³ dashboard VoltGo vá»›i 6 tháº». Prometheus láº¥y sá»‘ liá»‡u má»—i 15 giÃ¢y. voltgo_success báº±ng 1 khi hoÃ n thÃ nh, 0 khi chá» hoáº·c Ä‘ang cháº¡y, -1 khi lá»—i. Bá»™ máº«u gá»“m cáº£ dá»¯ liá»‡u cá»‘ tÃ¬nh thiáº¿u nÃªn quy táº¯c thiáº¿u dá»¯ liá»‡u cÃ³ thá»ƒ bÃ¡o Ä‘á»™ng nhÆ° dá»± kiáº¿n. Tá»‡p output/alerts.json chá»©a cáº£ ngoáº¡i lá»‡ Ä‘iá»‡n vÃ  tiá»n. Äá»ƒ tá»± báº­t thÃ´ng bÃ¡o Telegram, Ä‘áº·t VOLTGO_NOTIFY=1 vÃ  Ä‘iá»n hai biáº¿n TELEGRAM trong .env cá»§a riÃªng mÃ¬nh rá»“i táº¡o láº¡i dá»‹ch vá»¥ tÆ°Æ¡ng á»©ng. Máº·c Ä‘á»‹nh khÃ´ng gá»­i. Má»—i láº§n xuáº¥t cÃ³ thá»ƒ gá»­i thÃ´ng bÃ¡o má»›i, ká»ƒ cáº£ khi cháº¡y láº¡i.

## 3. Nguá»“n vÃ  thay Ä‘á»•i

MÃ¡y Ä‘o lÃ  JSONL ngÃ y chá»©a má»‘c UTC+7. Má»—i gÃ³i MQTT vÃ  Kafka cÃ³ tá»‘i Ä‘a 120 dÃ²ng. Producer dÃ¹ng má»™t partition cho phÃ¡t láº¡i phÃ²ng lab. Consumer Ä‘á»c tá»« offset Ä‘Ã¡nh dáº¥u cá»§a láº§n cháº¡y, kiá»ƒm tra sá»‘ dÃ²ng vÃ  SHA-256 trÆ°á»›c khi ghi Bronze. Tá»‡p transport.json ghi báº±ng chá»©ng cá»§a láº§n cháº¡y. ÄÃ¢y lÃ  phÃ¡t láº¡i theo lÃ´ há»¯u háº¡n. ChÆ°a pháº£i luá»“ng thiáº¿t bá»‹ hoáº¡t Ä‘á»™ng liÃªn tá»¥c. JSONL thÃ´ cÃ³ thá»ƒ Ä‘Æ°á»£c táº¡o láº¡i tá»« generate.py.

Äá»‘i vá»›i phiÃªn sáº¡c, PostgreSQL lÆ°u má»™t báº£n ghi outbox cho má»—i INSERT, UPDATE hoáº·c DELETE thá»±c sá»±. Worker chuyá»ƒn cÃ¡c thay Ä‘á»•i chÆ°a Ä‘Æ°á»£c xÃ¡c nháº­n sang topic voltgo.sessions.v1. Há»‡ thá»‘ng Ä‘á»c snapshot CSMS theo ngÃ y Ä‘á»ƒ tÃ­nh bÃ¡o cÃ¡o. Luá»“ng CDC dÃ nh cho theo dÃµi thay Ä‘á»•i vÃ  tÃ­ch há»£p vá» sau. Náº¿u Kafka Ä‘Ã£ nháº­n mÃ  giao dá»‹ch Ä‘Ã¡nh dáº¥u bá»‹ giÃ¡n Ä‘oáº¡n thÃ¬ láº§n cháº¡y sau cÃ³ thá»ƒ phÃ¡t láº¡i. Consumer háº¡ nguá»“n cáº§n loáº¡i trÃ¹ng theo change_id. Äá»ƒ quan sÃ¡t, sá»­a má»™t phiÃªn lab rá»“i cháº¡y láº¡i ngÃ y Ä‘Ã³ vá»›i --existing. KhÃ´ng sá»­a dá»¯ liá»‡u tháº­t.

Debezium lÃ  tÃ¹y chá»n bá»• sung, tÃ¡ch khá»i luá»“ng outbox. Cháº¡y scripts/windows/BAT_CDC_WAL.cmd sau CHAY_FULL. PostgreSQL lab Ä‘Ã£ báº­t wal_level=logical. Connect táº¡o publication voltgo_pub vÃ  slot voltgo_sessions, ghi topic voltgo.wal.csms.charging_sessions. KhÃ´ng cá»™ng gá»™p hai nguá»“n thay Ä‘á»•i. Dá»«ng Connect lÃ¢u cÃ³ thá»ƒ lÃ m slot máº¥t hiá»‡u lá»±c khi vÆ°á»£t giá»›i háº¡n WAL 512 MB. Theo dÃµi báº±ng truy váº¥n dÆ°á»›i vÃ  khá»Ÿi táº¡o láº¡i snapshot náº¿u cáº§n trong lab.

```sql
SELECT slot_name,active,wal_status,restart_lsn FROM pg_replication_slots;
SELECT operation, count(*), count(delivered_at) AS sent
FROM csms.session_outbox GROUP BY operation;
```

## 4. Kiá»ƒm soÃ¡t vÃ  phá»¥c há»“i

- Trong Docker, náº¿u thiáº¿u RAM, dá»«ng Airflow vÃ  giÃ¡m sÃ¡t trÆ°á»›c. CÃ³ thá»ƒ cháº¡y báº£n Full bá» Spark báº±ng lá»‡nh dÆ°á»›i, hoáº·c dÃ¹ng scripts/windows/CHAY_LOCAL.cmd.
- Náº¿u bÃ¡o lá»—i cá»•ng Ä‘Ã£ dÃ¹ng, Ä‘á»•i pháº§n cá»•ng bÃªn trÃ¡i trong Ã¡nh xáº¡ cá»§a Compose vÃ  cáº­p nháº­t káº¿t ná»‘i trÃªn mÃ¡y. CÃ¡c dá»‹ch vá»¥ bÃªn trong dÃ¹ng tÃªn DNS Docker.
- Náº¿u file Excel bá»‹ khÃ³a, Ä‘Ã³ng file trÆ°á»›c khi cháº¡y láº¡i. Náº¿u Docker khÃ´ng táº£i Ä‘Æ°á»£c image, kiá»ƒm tra máº¡ng vÃ  cháº¡y láº¡i bÆ°á»›c build. Báº£n Full cÃ i PySpark nÃªn láº§n táº¡o image Ä‘áº§u tiÃªn cáº§n táº£i nhiá»u dá»¯ liá»‡u.
- Kiá»ƒm tra file CSV trÃ¹ng khÃ³a, sai tiÃªu Ä‘á» hoáº·c thiáº¿u cá»™t khi pipeline dá»«ng. Thiáº¿u file Ä‘iá»‡n ná»™i bá»™ Ä‘Æ°á»£c giá»¯ láº¡i thÃ nh MISSING_INTERNAL. PhiÃªn qua Ä‘Ãªm cáº§n chá»‰ sá»‘ tá»«ng khoáº£ng vÃ  Ä‘ang Ä‘Æ°á»£c gáº¯n CHECK_SESSIONS.
- Lake Ä‘Æ°á»£c xá»­ lÃ½ cá»¥c bá»™, sau Ä‘Ã³ sao chÃ©p sang RustFS. CÃ¡c phÃ¢n vÃ¹ng cÃ³ cÃ¹ng ngÃ y vÃ  ká»‹ch báº£n Ä‘Æ°á»£c thay tháº¿ khi cháº¡y láº¡i. KhÃ´ng cÃ³ giao dá»‹ch phÃ¢n tÃ¡n giá»¯a file, PostgreSQL vÃ  RustFS. Náº¿u má»™t bÆ°á»›c lá»—i, Ä‘á»‘i chiáº¿u log vÃ  cháº¡y láº¡i toÃ n bá»™ ngÃ y.
- Náº¿u nÃ¢ng cáº¥p tá»« V1, dá»«ng Docker V1 trÆ°á»›c vÃ¬ cÃ³ thá»ƒ trÃ¹ng cá»•ng. TÃªn project má»›i lÃ  voltgo-full. scripts/windows/DUNG_DICH_VU.cmd khÃ´ng xÃ³a volume dá»¯ liá»‡u. Kafka Ä‘Æ¡n nÃºt dÃ nh cho lab, lá»‹ch sá»­ broker khÃ´ng Ä‘Æ°á»£c Ä‘áº£m báº£o qua láº§n táº¡o láº¡i container. KhÃ´i phá»¥c báº±ng nguá»“n vÃ  snapshot Ä‘Ã£ lÆ°u.

```powershell
docker compose -f compose.yaml -f compose.full.yaml run --rm full python full.py --no-spark --days 3
```

## 5. Báº£o máº­t vÃ  pháº¡m vi

Chá»‰ dÃ¹ng máº­t kháº©u demo trÃªn mÃ¡y riÃªng, khÃ´ng dÃ¹ng láº¡i trÃªn dá»‹ch vá»¥ cÃ´ng khai. sql/readonly.sql táº¡o role bÃ¡o cÃ¡o khÃ´ng cÃ³ quyá»n Ä‘Äƒng nháº­p, cáº§n cáº¥p cho tÃ i khoáº£n riÃªng náº¿u cÃ³. KhÃ´ng Ä‘Æ°a .env, token hoáº·c thÃ´ng tin khÃ¡ch hÃ ng lÃªn Git. CÃ¡c file máº«u lÃ  dá»¯ liá»‡u giáº£ láº­p. Bá»™ máº«u khÃ´ng bao gá»“m thÃ´ng tin Ä‘á»‹nh danh khÃ¡ch hÃ ng. GitHub Actions kiá»ƒm thá»­ Python vÃ  PostgreSQL lab, cháº¡y dbt vÃ  kiá»ƒm tra cÃº phÃ¡p Compose khi Ä‘áº©y lÃªn repo. ChÆ°a tá»± táº¡o repo hay phÃ¡t hÃ nh á»©ng dá»¥ng ra bÃªn ngoÃ i.

## 6. Lá»—i tá»«ng gáº·p trÃªn Windows

- Docker tráº£ vá» 403/401 khi kÃ©o image MinIO: báº£n nÃ y dÃ¹ng RustFS 1.1.0 trÃªn GHCR. TÃªn service `minio` vÃ  biáº¿n `VOLTGO_MINIO_PASSWORD` Ä‘Æ°á»£c giá»¯ Ä‘á»ƒ khÃ´ng Ä‘á»•i endpoint S3.
- Airflow bÃ¡o stale PID: báº£n nÃ y dá»n `airflow-webserver.pid` khi khá»Ÿi Ä‘á»™ng trong container Ä‘Æ¡n cá»§a lab. Náº¿u Ä‘ang dÃ¹ng báº£n cÅ© vÃ  Airflow Ä‘Ã£ dá»«ng, dÃ¹ng lá»‡nh sau rá»“i khá»Ÿi Ä‘á»™ng láº¡i; khÃ´ng xÃ³a volume.

```powershell
docker compose -f compose.yaml -f compose.full.yaml run --rm --no-deps --entrypoint bash airflow -c "rm -f /opt/af-state/airflow-webserver.pid"
docker compose -f compose.yaml -f compose.full.yaml up -d --no-deps airflow
```
- Debezium tráº£ 404 khi kiá»ƒm tra status ngay sau HTTP 201: báº£n nÃ y chá» vÃ  thá»­ láº¡i lá»—i táº¡m thá»i thay vÃ¬ dá»«ng ngay. Kiá»ƒm tra connector vÃ  task RUNNING cÃ¹ng dá»¯ liá»‡u trong Kafka trÆ°á»›c khi káº¿t luáº­n.
- KhÃ´ng dÃ¹ng `docker compose down -v` náº¿u cÃ²n cáº§n cÃ¡c volume. DÃ¹ng `docker compose stop` (kÃ¨m cÃ¡c file Compose Ä‘Ã£ báº­t) Ä‘á»ƒ dá»«ng khi khÃ´ng thá»±c hÃ nh.

