# Kiểm thử và bằng chứng

## Kết quả bản lab trên Windows (23/12/2026)

| Thành phần | Bằng chứng người thực hành đã cung cấp |
|---|---|
| PostgreSQL | 45 dòng `csms.charging_sessions` |
| Tài chính | 36 OK, 3 PAYMENT, 3 BANK, 3 INVOICE |
| MQTT → Kafka → Bronze | Log xác nhận 25.923 bản tin/lượt |
| Spark local | Mã chạy thành công, báo cáo 3 dòng cho kịch bản clean |
| dbt | PASS=19, WARN=0, ERROR=0 (5 models + 14 tests) |
| Full ba ngày | 18 dòng điện, 9 ngoại lệ thanh toán |
| Debezium | Connector RUNNING, task RUNNING, đọc JSON snapshot op=r từ topic voltgo.wal.csms.charging_sessions |
| RustFS | Console: bucket voltgo-lab, 78 đối tượng, 26,2 MiB |
| Prometheus | voltgo target UP (1/1) |
| Grafana | 6 chỉ số, trạng thái thành công, 6 dòng lần chạy một ngày, 1 vượt ngưỡng, 2 thiếu dữ liệu, 1 sự kiện trùng và 3 ngoại lệ tài chính |
| Airflow tích hợp | Lần chạy 17:00:56 giờ Việt Nam ngày 23/12, cả 3 task xanh; log Spark, Uploaded to voltgo-lab, SUCCESS 6 rows và exit code 0 |

Bản archive GitHub bổ sung hai bản vá khởi động (stale PID, status 404 tạm thời), đổi image Object Storage sang RustFS, làm sạch runtime và cập nhật tài liệu. Các bản vá mới cần được xác nhận khi chạy lại Docker trên máy Windows; bảng trên ghi lại kết quả bản đã vận hành, không khẳng định toàn bộ bản archive mới đã chạy Docker.

## Kiểm tra mẫu tĩnh

```powershell
python ops/validate_sample.py
```

Mẫu trong docs/demo phải có 18 dòng, 45 phiên, 9 ngoại lệ; kiểm tra bridge tài chính và khóa fact. Dùng thêm `--live` chỉ khi đã tạo lại report đủ ba ngày.

## Kiểm thử tự động và CI

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -v
docker compose -f compose.yaml -f compose.full.yaml -f compose.cdc.yaml config -q
```

Test local dùng DuckDB; test PostgreSQL cần DB lab riêng và biến VOLTGO_TEST_PG=1 (có tác động lên dữ liệu mẫu). CI tại .github/workflows/pipeline.yml tạo database riêng để chạy unit/integration tests, dbt và kiểm tra cấu hình. Chưa có lượt CI trên GitHub được xác nhận.

## Chưa có bằng chứng kiểm thử

- Debezium với đầy đủ INSERT/UPDATE/DELETE thực tế và consumer áp dụng thay đổi vào mart.
- Mất node, phục hồi disaster, hiệu năng tải lớn, HA, tải qua nhiều container/cluster.
- Kết nối AWS hoặc cloud, Power BI Desktop, thông báo Telegram.
- Bảo mật production, IAM nhiều người dùng, dữ liệu thật và sai lệch thật.

Không dùng các số demo làm số liệu kinh doanh doanh nghiệp thật.

## Kiểm thử lại bản GitHub-ready

Bản mã nguồn này được chạy trong môi trường kiểm thử riêng với PostgreSQL và Python 3.12:

- 11/11 unit/integration tests PASS, trong đó có hai test mô phỏng tình huống Debezium status 404 rồi RUNNING và task FAILED.
- `full.py --date 2026-12-21 --days 3 --no-spark --no-stream --no-s3`: thành công; 5 model + 14 dbt tests PASS, xuất 18 dòng điện và 9 ngoại lệ tài chính.
- `ops/validate_sample.py` và `ops/validate_sample.py --live`: PASS.
- Kiểm tra cú pháp Bash, Python và đọc YAML ba file Compose: PASS. Kiểm tra Git index loại bỏ data/lake/output/.env và cache: PASS.

Lần kiểm thử lại này không dùng Docker daemon, nên chưa xác nhận toàn bộ Docker stack của archive mới. Các màn hình và log Docker trên Windows được ghi nhận ở bảng đầu, từ lần chạy đã thành công trước đó. CI GitHub chưa được kích hoạt.
