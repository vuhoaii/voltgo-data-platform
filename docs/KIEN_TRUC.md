# Kiáº¿n trÃºc vÃ  thiáº¿t káº¿ ká»¹ thuáº­t

## Má»¥c tiÃªu vÃ  ranh giá»›i

VoltGo lÃ  doanh nghiá»‡p giáº£ láº­p 3 tráº¡m sáº¡c táº¡i HÃ  Ná»™i. PhÃ²ng váº­n hÃ nh cáº§n Ä‘á»‘i soÃ¡t Ä‘iá»‡n háº±ng ngÃ y theo tráº¡m; tÃ i chÃ­nh cáº§n Ä‘á»‘i soÃ¡t má»—i phiÃªn Ä‘Ã£ hoÃ n táº¥t vá»›i hÃ³a Ä‘Æ¡n, thanh toÃ¡n, hoÃ n tiá»n vÃ  tiá»n ngÃ¢n hÃ ng. Hai ká»‹ch báº£n clean/dirty dÃ¹ng chung phiÃªn sáº¡c, khÃ´ng Ä‘Æ°á»£c cá»™ng doanh thu hai láº§n.

## Háº¡t dá»¯ liá»‡u (grain)

| Táº­p dá»¯ liá»‡u | Háº¡t vÃ  khÃ³a |
|---|---|
| Meter event | Má»™t báº£n tin theo event_id; má»‘c Ä‘o 10 giÃ¢y, cÃ³ hai biÃªn ngÃ y |
| CSMS | Má»™t báº£n ghi cho session_id; quan há»‡ tráº¡m â†’ trá»¥ â†’ cá»•ng â†’ phiÃªn |
| Äiá»‡n ná»™i bá»™ | NgÃ y + station_id + device_type |
| Warehouse fact | report_date + station_id + scenario |
| Financial mart | Má»™t phiÃªn hoÃ n táº¥t theo session_id, tá»•ng há»£p cÃ¡c payment event trÆ°á»›c khi join |

CÃ¡c khÃ³a vÃ  cá»™t Ä‘áº§y Ä‘á»§ trong [DU_LIEU.md](DU_LIEU.md) vÃ  DDL `sql/source.sql`, `sql/warehouse.sql`, `sql/business_demo.sql`.

## Quy trÃ¬nh xá»­ lÃ½

1. `generate.py` táº¡o CSV nguá»“n, JSONL cÃ´ng tÆ¡, dá»¯ liá»‡u ná»™i bá»™. KhÃ´ng cáº§n API thá»±c táº¿.
2. `pipeline/storage.py` náº¡p nguá»“n vÃ o PostgreSQL (trá»« khi dÃ¹ng --existing), trÃ­ch xuáº¥t snapshot theo ngÃ y giá» Viá»‡t Nam. `pipeline/transport.py` phÃ¡t láº¡i máº«u cÃ´ng tÆ¡ qua MQTT QoS 1, chuyá»ƒn tiáº¿p gÃ³i vÃ o Kafka vÃ  Ä‘á»‘i chiáº¿u sá»‘ dÃ²ng, SHA256.
3. `run.py` ghi Bronze trong thÆ° má»¥c táº¡m theo partition. Má»—i bá»™ dá»¯ liá»‡u Ä‘Æ°á»£c xá»­ lÃ½ Ä‘á»™c láº­p.
4. `pipeline/spark_meter.py` xáº¿p háº¡ng sá»± kiá»‡n, chá»n má»™t hÃ ng theo khÃ³a vÃ  phÃ¡t hiá»‡n xung Ä‘á»™t. `pipeline/transform.py` + `sql/transform.sql` dÃ¹ng DuckDB Ä‘á»ƒ chuáº©n hÃ³a, kiá»ƒm tra biÃªn ngÃ y, tÃ­nh Ä‘iá»‡n Ä‘áº§u vÃ o, tá»•ng cÃ¡c phiÃªn vÃ  Ä‘iá»‡n ná»™i bá»™, ghi Silver Parquet vÃ  Gold.
5. `pipeline/storage.py::mirror` táº£i tá»‡p tá»« phÃ¢n vÃ¹ng sang RustFS thÃ´ng qua boto3 (S3 path-style). KhÃ´ng dÃ¹ng Spark Ä‘á»c trá»±c tiáº¿p S3. Sau Ä‘Ã³ publish káº¿t quáº£ vÃ o warehouse; láº§n cháº¡y láº¡i thay cÃ¡c hÃ ng Ä‘Ãºng ngÃ y/ká»‹ch báº£n, khÃ´ng nhÃ¢n Ä‘Ã´i khÃ³a fact.
6. `full.py` dá»±ng dá»¯ liá»‡u tÃ i chÃ­nh giáº£ láº­p vÃ  cháº¡y dbt. CÃ¡c view mart phá»¥c vá»¥ bÃ¡o cÃ¡o nÄƒng lÆ°á»£ng, tÃ i chÃ­nh, chá»‰ sá»‘ máº¡ng lÆ°á»›i, chi phÃ­ vÃ  hÃ ng Ä‘á»£i rÃ  soÃ¡t.
7. dbt build táº¡o mÃ´ hÃ¬nh vÃ  cháº¡y tests; khi bÆ°á»›c kiá»ƒm thá»­ thÃ nh cÃ´ng, publish HTML, CSV, alerts vÃ  metrics. Prometheus thu metrics tá»« exporter; Grafana trÃ¬nh bÃ y tráº¡ng thÃ¡i.
8. Airflow cháº¯p ná»‘i ba bÆ°á»›c ingest â†’ model â†’ publish. Náº¿u cháº¡y bÃ¹/ghi dá»¯ liá»‡u, trÃ¡nh cháº¡y song song vá»›i DAG.

## Hai luá»“ng CDC

- Outbox: trigger cÃ¹ng transaction vá»›i phiÃªn sáº¡c, worker Ä‘áº©y thay Ä‘á»•i xuá»‘ng `voltgo.sessions.v1`. CÃ³ thá»ƒ phÃ¡t láº¡i sau sá»± cá»‘; consumer tÆ°Æ¡ng lai cáº§n dÃ¹ng change_id Ä‘á»ƒ xá»­ lÃ½ trÃ¹ng.
- Debezium: logical replication cá»§a PostgreSQL, ghi `voltgo.wal.csms.charging_sessions` vá»›i before/after/op. Äá»™c láº­p vá»›i outbox. Demo trÃªn Windows Ä‘Ã£ Ä‘á»c snapshot Ä‘áº§u (op=r), connector vÃ  task RUNNING.
- Cáº£ hai luá»“ng phá»¥c vá»¥ nghiÃªn cá»©u tÃ­ch há»£p thay Ä‘á»•i; **pipeline Ä‘á»‘i soÃ¡t hiá»‡n Ä‘á»c snapshot tá»« PostgreSQL**, chÆ°a dÃ¹ng consumer CDC Ä‘á»ƒ cáº­p nháº­t incremental mart.

## Trade-offs

| CÃ´ng cá»¥ | LÃ½ do dÃ¹ng trong lab | Giá»›i háº¡n hiá»‡n táº¡i |
|---|---|---|
| MQTT + Kafka | TÃ¡ch giao tiáº¿p thiáº¿t bá»‹ vÃ  pipeline; buffer/replay | PhÃ¡t láº¡i batch há»¯u háº¡n, Kafka má»™t node |
| Spark + DuckDB | Tráº£i nghiá»‡m dedup vá»›i Spark vÃ  biáº¿n Ä‘á»•i SQL nhanh trÃªn mÃ¡y cÃ¡ nhÃ¢n | Spark local; chÆ°a Ä‘o kháº£ nÄƒng scale cluster |
| RustFS | LÆ°u object tÆ°Æ¡ng thÃ­ch S3, kiá»ƒm thá»­ cÃ¡ch tá»• chá»©c partition | Báº£n sao lake cá»¥c bá»™; khÃ´ng pháº£i triá»ƒn khai AWS S3 |
| PostgreSQL + dbt | Kho quan há»‡, khÃ³a fact, model vÃ  kiá»ƒm thá»­ logic nghiá»‡p vá»¥ | Nguá»“n/kho/tÃ i chÃ­nh chung server lab |
| Airflow | Lá»‹ch, dependency, retry vÃ  giÃ¡m sÃ¡t cÃ´ng viá»‡c | SQLite, SequentialExecutor |
| Prometheus + Grafana | Quan sÃ¡t káº¿t quáº£ láº§n cháº¡y gáº§n nháº¥t | KhÃ´ng thay tháº¿ monitoring toÃ n bá»™ cluster |

## Äá»‘i soÃ¡t

Äiá»‡n chÃªnh lá»‡ch = Ä‘iá»‡n Ä‘áº§u vÃ o âˆ’ Ä‘iá»‡n sáº¡c xe âˆ’ Ä‘iá»‡n ná»™i bá»™. Tá»· lá»‡ so vá»›i Ä‘áº§u vÃ o, chá»‰ cáº£nh bÃ¡o khi trÃªn 5%; dá»¯ liá»‡u thiáº¿u khÃ´ng Ä‘Æ°á»£c thay báº±ng sá»‘ 0. CÃ´ng tÆ¡ reset vÃ  phiÃªn qua Ä‘Ãªm cáº§n rÃ  soÃ¡t thÃªm.

HÃ³a Ä‘Æ¡n dá»± kiáº¿n = kWh Ã— Ä‘Æ¡n giÃ¡ Ã— (1 âˆ’ chiáº¿t kháº¥u). Sá»‘ cáº§n thu = hÃ³a Ä‘Æ¡n âˆ’ credit. Sá»‘ Ä‘Ã£ thu = cÃ¡c láº§n CHARGE thÃ nh cÃ´ng âˆ’ REFUND thÃ nh cÃ´ng. Sá»‘ vá» ngÃ¢n hÃ ng ká»³ vá»ng = Ä‘Ã£ thu âˆ’ phÃ­. PhÃ¢n biá»‡t sai lá»‡ch hÃ³a Ä‘Æ¡n, thiáº¿u tiá»n thu, sai lá»‡ch settlement; khÃ´ng Ä‘áº¿m má»—i láº§n retry nhÆ° má»™t giao dá»‹ch má»›i.

## HÆ°á»›ng cáº£i tiáº¿n

CDC consumer cÃ³ checkpoint vÃ  dedup; source tháº­t hoáº·c API; atomic publication/manifest; partitions cÃ³ retention; Airflow metadata trÃªn PostgreSQL, nhiá»u worker; security vÃ  secret manager; test phá»¥c há»“i vÃ  benchmark quy mÃ´; káº¿t ná»‘i BI tháº­t. ChÆ°a tuyÃªn bá»‘ cÃ¡c pháº§n nÃ y Ä‘Ã£ xÃ¢y xong.

