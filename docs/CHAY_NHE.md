# VoltGo DE Â· Äá»‘i soÃ¡t Ä‘iá»‡n nÄƒng tráº¡m sáº¡c

**Má»Ÿ ngay** báº±ng cÃ¡ch vÃ o `docs/demo` rá»“i nháº¥p Ä‘Ãºp `dashboard.html`. Dá»¯ liá»‡u máº«u tá»« 21 Ä‘áº¿n 23/12/2026 Ä‘Ã£ náº±m trong file, khÃ´ng cáº§n káº¿t ná»‘i Internet Ä‘á»ƒ xem. Thá»­ chuyá»ƒn tá»« â€œÄáº§y Ä‘á»§â€ sang â€œMÃ´ phá»ng lá»—iâ€ vÃ  chá»n ngÃ y khÃ¡c. NÃºt táº£i CSV xuáº¥t Ä‘Ãºng ngÃ y vÃ  ká»‹ch báº£n Ä‘ang xem.

## 1 Â· Cháº¡y trÃªn Windows

Giáº£i nÃ©n toÃ n bá»™ ZIP vÃ o thÆ° má»¥c riÃªng, vÃ­ dá»¥ `E:\VoltGo_DE`. ÄÃ³ng cÃ¡c file CSV Ä‘ang má»Ÿ trong Excel trÆ°á»›c khi cháº¡y láº¡i. Chá»n má»™t trong hai cÃ¡ch.

| Má»¥c tiÃªu | Nháº¥p Ä‘Ãºp | Cáº§n cÃ³ |
|---|---|---|
| Xem cÃ¡ch SQL biáº¿n Ä‘á»•i 3 nguá»“n dá»¯ liá»‡u, cháº¡y nhanh trÃªn laptop | scripts/windows/CHAY_LOCAL.cmd | Python 3.12 64-bit, Internet láº§n Ä‘áº§u Ä‘á»ƒ cÃ i DuckDB trong .venv |
| Thá»±c hÃ nh Ä‘á»c PostgreSQL vÃ  ghi kho dá»¯ liá»‡u, lÆ°u thÃªm báº£n sao RustFS | scripts/windows/CHAY_DOCKER.cmd | Docker Desktop, Linux containers, Internet Ä‘á»ƒ táº£i image vÃ  thÆ° viá»‡n |

Hai cÃ¡ch Ä‘á»u táº¡o dá»¯ liá»‡u giáº£ láº­p 3 ngÃ y, má»—i ngÃ y 3 tráº¡m vÃ  2 ká»‹ch báº£n. Cáº£ hai ghi vÃ o cÃ¹ng thÆ° má»¥c dá»± Ã¡n nÃªn hÃ£y cháº¡y láº§n lÆ°á»£t. Äá»£i dÃ²ng SUCCESS rá»“i xem dashboard. Dá»¯ liá»‡u tháº­t cá»§a doanh nghiá»‡p khÃ´ng Ä‘Æ°á»£c sá»­ dá»¥ng.

**Cháº¡y báº±ng PowerShell vá»›i Docker** náº¿u muá»‘n theo dÃµi tá»«ng bÆ°á»›c.

```powershell
docker compose up -d db minio
docker compose build etl
docker compose run --rm etl
Start-Process .\output\dashboard.html
```

Xem tráº¡ng thÃ¡i báº±ng `docker compose ps`, xem log nguá»“n báº±ng `docker compose logs db minio`. Dá»«ng dá»‹ch vá»¥ báº±ng `docker compose down`. Lá»‡nh nÃ y giá»¯ volume dá»¯ liá»‡u. Náº¿u sá»­a Python, SQL hoáº·c template, cháº¡y láº¡i bÆ°á»›c build trÆ°á»›c khi cháº¡y etl.

**Cháº¡y báº±ng Python** trong thÆ° má»¥c Ä‘Ã£ giáº£i nÃ©n.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install duckdb==1.5.6
.\.venv\Scripts\python.exe run.py --days 3
```

Náº¿u lá»‡nh py khÃ´ng cÃ³, dÃ¹ng python. Náº¿u mÃ¡y cháº·n file lá»‡nh táº£i xuá»‘ng, má»Ÿ PowerShell vÃ  dÃ¹ng cÃ¡c lá»‡nh trÃªn.

## 2 Â· BÃ i toÃ¡n vÃ  luá»“ng cháº¡y

PhÃ²ng váº­n hÃ nh muá»‘n biáº¿t má»—i tráº¡m nháº­n bao nhiÃªu Ä‘iá»‡n, giao cho xe bao nhiÃªu vÃ  sá»­ dá»¥ng ná»™i bá»™ bao nhiÃªu. ChÃªnh lá»‡ch vÆ°á»£t 5% cáº§n Ä‘iá»u tra. ÄÃ¢y lÃ  ngÆ°á»¡ng do bÃ i táº­p Ä‘áº·t ra, chÆ°a Ä‘á»§ Ä‘á»ƒ káº¿t luáº­n cÃ³ tháº¥t thoÃ¡t.

1. **Nguá»“n** Â· `generate.py` sinh 5 phiÃªn sáº¡c má»—i tráº¡m, cÃ´ng tÆ¡ tÃ­ch lÅ©y theo má»‘c 10 giÃ¢y vÃ  CSV Ä‘iá»‡n ná»™i bá»™ cá»§a bá»‘n loáº¡i thiáº¿t bá»‹. Dá»¯ liá»‡u cÃ³ thá»ƒ tÃ¡i táº¡o. Báº£n Docker náº¡p 4 báº£ng CSMS lÆ°u trong PostgreSQL. Hai ká»‹ch báº£n dÃ¹ng chung cÃ¡c phiÃªn, khÃ¡c nhau á»Ÿ cáº£m biáº¿n vÃ  file ná»™i bá»™.
2. **TrÃ­ch xuáº¥t** Â· `pipeline/storage.py` Ä‘á»c láº¡i cÃ¡c báº£ng danh má»¥c vÃ  phiÃªn cÃ³ thá»i gian giao vá»›i ngÃ y cáº§n xá»­ lÃ½, theo giá» Viá»‡t Nam. CÃ¡c lá»‡nh Ä‘á»c cá»§a má»™t ngÃ y dÃ¹ng cÃ¹ng má»™t snapshot PostgreSQL. Báº£n local Ä‘á»c trá»±c tiáº¿p 4 file CSMS.
3. **Bronze** Â· `run.py` lÆ°u báº£n trÃ­ch xuáº¥t CSMS, JSONL cÃ´ng tÆ¡ vÃ  Ä‘iá»‡n ná»™i bá»™ vÃ o phÃ¢n vÃ¹ng ngÃ y. Náº¿u thiáº¿u cáº£ tá»‡p ná»™i bá»™ thÃ¬ ghi log vÃ  táº¡o CSV chá»‰ cÃ³ tiÃªu Ä‘á» Ä‘á»ƒ gáº¯n tráº¡ng thÃ¡i thiáº¿u dá»¯ liá»‡u.
4. **Silver** Â· `pipeline/transform.py` vÃ  `sql/transform.sql` dÃ¹ng DuckDB Ä‘á»ƒ Ã©p kiá»ƒu, kiá»ƒm tra khÃ³a, loáº¡i trÃ¹ng theo event_id, tÃ¬m cÃ´ng tÆ¡ giáº£m, ghÃ©p phiÃªn vá»›i tráº¡m vÃ  ghi Parquet nÃ©n ZSTD. CÃ³ thá»ƒ xem báº£n ghi trÃ¹ng hoáº·c xung Ä‘á»™t trong meter_review.csv.
5. **Gold** Â· Tá»«ng nguá»“n Ä‘Æ°á»£c tá»•ng há»£p Ä‘á»™c láº­p theo tráº¡m vÃ  ngÃ y trÆ°á»›c khi ghÃ©p. Xuáº¥t daily.parquet vÃ  report.csv. Cháº¿ Ä‘á»™ Docker sao chÃ©p cÃ¡c tá»‡p Bronze, Silver, Gold lÃªn RustFS qua API S3. QuÃ¡ trÃ¬nh biáº¿n Ä‘á»•i Ä‘á»c báº£n cá»¥c bá»™.
6. **Kho dá»¯ liá»‡u** Â· Cháº¿ Ä‘á»™ PostgreSQL ghi `dw.dim_station`, `dw.dim_date` vÃ  `dw.fact_daily_energy`. Má»—i láº§n náº¡p thay phÃ¢n vÃ¹ng ngÃ y vÃ  ká»‹ch báº£n trong má»™t giao dá»‹ch. Cháº¡y láº¡i khÃ´ng nhÃ¢n Ä‘Ã´i khÃ³a. Hai schema csms vÃ  dw dÃ¹ng chung má»™t server cho bÃ i táº­p.
7. **Äáº§u ra** Â· `output/report.csv` chá»©a táº¥t cáº£ dÃ²ng cá»§a láº§n cháº¡y gáº§n nháº¥t. `review.csv` giá»¯ cáº£ cáº£nh bÃ¡o, dá»¯ liá»‡u thiáº¿u vÃ  sá»± kiá»‡n láº·p. `dashboard.html` Ä‘á»c dá»¯ liá»‡u nhÃºng trá»±c tiáº¿p. Nháº­t kÃ½ náº±m á»Ÿ `output/run.log`.

TÃ¬m má»™t phÃ¢n vÃ¹ng táº¡i `lake/scenario=clean/date=2026-12-21/`. Tá»‡p Bronze, Silver vÃ  Gold Ä‘Æ°á»£c ghi Ä‘Ã¨ theo ngÃ y khi cháº¡y láº¡i. Náº¿u cáº§n lÆ°u má»™t phiÃªn báº£n lá»‹ch sá»­, sao chÃ©p phÃ¢n vÃ¹ng trÆ°á»›c khi cháº¡y. PostgreSQL vÃ  RustFS lÆ°u Ä‘á»™c láº­p nÃªn náº¿u lá»—i giá»¯a chá»«ng cáº§n xá»­ lÃ½ nguyÃªn nhÃ¢n rá»“i cháº¡y láº¡i cÃ¹ng ngÃ y. Chá»‰ cháº¡y má»™t tiáº¿n trÃ¬nh ghi táº¡i má»™t thá»i Ä‘iá»ƒm.

## 3 Â· Äá»c káº¿t quáº£ vÃ  thá»­ kháº¯c phá»¥c lá»—i

NgÃ y 21/12, HÃ  ÄÃ´ng cÃ³ chá»‰ sá»‘ cÃ´ng tÆ¡ tÄƒng tá»« 15.000 Ä‘áº¿n 15.500 kWh. NÄƒm phiÃªn cá»™ng láº¡i 450 kWh. Äiá»‡n ná»™i bá»™ lÃ  35 kWh. CÃ²n láº¡i 15 kWh, tÆ°Æ¡ng Ä‘Æ°Æ¡ng 3%. Cáº§u Giáº¥y Ä‘Ãºng 5% nÃªn chÆ°a cáº£nh bÃ¡o. Thanh XuÃ¢n chÃªnh 80 trÃªn 300 kWh, tÆ°Æ¡ng Ä‘Æ°Æ¡ng 26,67%. Tá»· lá»‡ chung cá»§a ba tráº¡m lÃ  105 trÃªn 1.000 kWh, tá»©c 10,5%.

| TÃ¬nh huá»‘ng | Quy táº¯c |
|---|---|
| OK, ALERT | Tá»« 0 Ä‘áº¿n 5% hoáº·c trÃªn 5%. So sÃ¡nh trÆ°á»›c khi lÃ m trÃ²n |
| NEGATIVE | Äiá»‡n Ä‘Ã£ phÃ¢n bá»• vÆ°á»£t Ä‘iá»‡n Ä‘áº§u vÃ o |
| MISSING_BOUNDARY, MISSING_TICKS | Thiáº¿u má»‘c biÃªn hoáº·c thiáº¿u má»‘c giá»¯a ngÃ y |
| MISSING_INTERNAL | Thiáº¿u hoáº·c sai bá»™ bá»‘n thiáº¿t bá»‹ ná»™i bá»™ |
| CHECK_METER | CÃ´ng tÆ¡ giáº£m, tráº¡ng thÃ¡i báº¥t thÆ°á»ng, má»‘c khÃ´ng há»£p lá»‡, xung Ä‘á»™t hoáº·c Ä‘áº§u vÃ o khÃ´ng dÆ°Æ¡ng |
| CHECK_SESSIONS | Thiáº¿u phiÃªn hoÃ n táº¥t, trÃ¹ng mÃ£, phiÃªn khÃ´ng há»£p lá»‡ hoáº·c qua Ä‘Ãªm |

Báº£n lá»—i ngÃ y 21/12 loáº¡i má»™t sá»± kiá»‡n láº·p á»Ÿ HÃ  ÄÃ´ng. Cáº§u Giáº¥y máº¥t má»‘c chá»‘t ngÃ y, Thanh XuÃ¢n thiáº¿u Ä‘iá»‡n ná»™i bá»™. Dashboard ghi rÃµ chá»‰ 1/3 tráº¡m Ä‘á»§ Ä‘iá»u kiá»‡n cá»™ng vÃ o tá»•ng. Dáº¥u gáº¡ch ngang biá»ƒu thá»‹ chÆ°a tÃ­nh Ä‘Æ°á»£c.

**Thá»­ sá»­a nguá»“n Ä‘áº¿n muá»™n** sau khi cháº¡y local. DÃ¹ng PowerShell Ä‘á»ƒ bá»• sung láº¡i tá»‡p Ä‘iá»‡n ná»™i bá»™ vÃ  xá»­ lÃ½ riÃªng má»™t phÃ¢n vÃ¹ng.

```powershell
Copy-Item .\data\2026-12-21_clean\internal_consumption_20261221.csv .\data\2026-12-21_dirty\
.\.venv\Scripts\python.exe run.py --date 2026-12-21 --scenario dirty --existing
```

Ká»³ vá»ng Thanh XuÃ¢n chuyá»ƒn sang ALERT, Cáº§u Giáº¥y váº«n thiáº¿u má»‘c chá»‘t. Bá» `--existing` Ä‘á»ƒ sinh láº¡i nguá»“n máº«u vÃ  khÃ´i phá»¥c lá»—i. Náº¿u dÃ¹ng PostgreSQL, `--existing` Ä‘á»c cÃ¡c phiÃªn tá»« CSMS Ä‘ang cÃ³ vÃ  bá» qua bÆ°á»›c ghi nguá»“n. DÃ¹ng cháº¿ Ä‘á»™ nÃ y sau khi tá»± sá»­a dá»¯ liá»‡u. CÃ¡c lá»‡nh máº·c Ä‘á»‹nh cÃ³ thá»ƒ ghi Ä‘Ã¨ nguá»“n máº«u cÃ¹ng ngÃ y vÃ  cÃ¹ng mÃ£, chá»‰ dÃ¹ng trong database thá»±c hÃ nh.

## 4 Â· Thá»±c hÃ nh vá»›i PostgreSQL vÃ  RustFS

Sau khi cháº¡y Docker, cÃ³ thá»ƒ káº¿t ná»‘i DBeaver tá»›i mÃ¡y cá»¥c bá»™ á»Ÿ cá»•ng 55433 vá»›i database vÃ  user `voltgo`, máº­t kháº©u lab máº·c Ä‘á»‹nh `demo-local-pg16`. Má»Ÿ `sql/explore.sql` Ä‘á»ƒ xem cÃ¡c cÃ¢u truy váº¥n máº«u. Kiá»ƒm tra trá»±c tiáº¿p trong PowerShell báº±ng

```powershell
docker compose exec db psql -U voltgo -d voltgo -c "SELECT * FROM dw.needs_review ORDER BY report_date, station_id"
docker compose run --rm etl python run.py --pg --s3 --date 2026-12-21 --scenario clean --existing
```

Console RustFS á»Ÿ [localhost cá»•ng 19001](http://localhost:19001), user `voltgolab`, máº­t kháº©u lab `demo-local-minio`. Bucket `voltgo-lab` chá»©a phÃ¢n vÃ¹ng nhÆ° thÆ° má»¥c lake. API sá»­ dá»¥ng cá»•ng 19000 trÃªn mÃ¡y chá»§. CÃ¡c cá»•ng Ä‘Æ°á»£c giá»›i háº¡n á»Ÿ loopback. CÃ³ thá»ƒ thay máº­t kháº©u báº±ng VOLTGO_PASSWORD vÃ  VOLTGO_MINIO_PASSWORD trong file .env trÆ°á»›c láº§n khá»Ÿi táº¡o Ä‘áº§u tiÃªn. ÄÃ¢y lÃ  cáº¥u hÃ¬nh lab, khÃ´ng triá»ƒn khai cÃ´ng khai.

## 5 Â· Kiá»ƒm thá»­ vÃ  lá»‹ch cháº¡y tÃ¹y chá»n

```powershell
.\.venv\Scripts\python.exe -m unittest discover -v
docker compose run --rm -e VOLTGO_TEST_PG=1 etl python -m unittest discover -v
```

TÃ¡m kiá»ƒm thá»­ cháº¡y local (gá»“m hai kiá»ƒm thá»­ mÃ´ phá»ng tráº¡ng thÃ¡i Debezium). NhÃ³m kiá»ƒm thá»­ PostgreSQL ghi vÃ  sá»­a dá»¯ liá»‡u máº«u trÃªn PostgreSQL lab rá»“i náº¡p láº¡i nguá»“n máº«u. Cháº¡y trong mÃ´i trÆ°á»ng thá»±c hÃ nh riÃªng. Kiá»ƒm thá»­ kiá»ƒm tra viá»‡c Ä‘á»c trá»±c tiáº¿p thay Ä‘á»•i tá»« CSMS, chá»‘ng trÃ¹ng khi náº¡p láº¡i, Ã¡p dá»¥ng ngÆ°á»¡ng 5%, Ä‘á»“ng há»“ bá»‹ reset vÃ  dá»¯ liá»‡u Ä‘áº¿n muá»™n.

Äá»ƒ cháº¡y lá»‹ch 07 giá» Viá»‡t Nam, giá»¯ lá»‡nh sau hoáº¡t Ä‘á»™ng khi mÃ¡y Ä‘ang báº­t. Lá»‡nh xá»­ lÃ½ dá»¯ liá»‡u mÃ´ phá»ng sáº¡ch ngÃ y hÃ´m trÆ°á»›c, thá»­ láº¡i tá»‘i Ä‘a hai láº§n khi lá»—i. DÃ¹ng Ctrl+C Ä‘á»ƒ dá»«ng. Khi mÃ¡y táº¯t, cáº§n cháº¡y bÃ¹ báº±ng --date vÃ  --days. Lá»‹ch khÃ´ng tá»± cÃ i vÃ o há»‡ Ä‘iá»u hÃ nh.

```powershell
docker compose run --rm etl python schedule_daily.py --pg --s3
```

## 6 Â· Pháº¡m vi riÃªng cá»§a báº£n cháº¡y nháº¹

Hai cháº¿ Ä‘á»™ cháº¡y nháº¹ nÃ y cháº¡y theo lÃ´ tá»«ng ngÃ y, dÃ¹ng Python vÃ  DuckDB Ä‘á»ƒ thá»±c hÃ nh trÃªn laptop. CÃ´ng tÆ¡ Ä‘Æ°á»£c sinh theo bÆ°á»›c 10 giÃ¢y, chÆ°a cÃ³ Kafka hay MQTT. CÃ³ thá»ƒ phÃ¡t láº¡i JSON ra terminal báº±ng `python generate.py --stream --interval 1 --days 1`. Äá»c README.md táº¡i thÆ° má»¥c gá»‘c Ä‘á»ƒ cháº¡y Spark, Airflow vÃ  dbt. CÃ¡c phiÃªn qua Ä‘Ãªm cáº§n dá»¯ liá»‡u Ä‘o chi tiáº¿t trÆ°á»›c khi phÃ¢n bá»•. BÃ¡o cÃ¡o HTML vÃ  CSV thay Ä‘á»•i theo láº§n cháº¡y. ChÆ°a cÃ³ thÃ´ng bÃ¡o gá»­i ra ngoÃ i. MÃ´ hÃ¬nh máº«u gá»“m ba tráº¡m, chÆ°a Ä‘o hiá»‡u nÄƒng trÃªn quy mÃ´ 500 tráº¡m.

