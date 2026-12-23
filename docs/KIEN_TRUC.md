# Kiến trúc và thiết kế kỹ thuật

## Mục tiêu và ranh giới

VoltGo là doanh nghiệp giả lập 3 trạm sạc tại Hà Nội. Phòng vận hành cần đối soát điện hằng ngày theo trạm; tài chính cần đối soát mỗi phiên đã hoàn tất với hóa đơn, thanh toán, hoàn tiền và tiền ngân hàng. Hai kịch bản clean/dirty dùng chung phiên sạc, không được cộng doanh thu hai lần.

## Hạt dữ liệu (grain)

| Tập dữ liệu | Hạt và khóa |
|---|---|
| Meter event | Một bản tin theo event_id; mốc đo 10 giây, có hai biên ngày |
| CSMS | Một bản ghi cho session_id; quan hệ trạm → trụ → cổng → phiên |
| Điện nội bộ | Ngày + station_id + device_type |
| Warehouse fact | report_date + station_id + scenario |
| Financial mart | Một phiên hoàn tất theo session_id, tổng hợp các payment event trước khi join |

Các khóa và cột đầy đủ trong [DU_LIEU.md](DU_LIEU.md) và DDL `sql/source.sql`, `sql/warehouse.sql`, `sql/business_demo.sql`.

## Quy trình xử lý

1. `generate.py` tạo CSV nguồn, JSONL công tơ, dữ liệu nội bộ. Không cần API thực tế.
2. `pipeline/storage.py` nạp nguồn vào PostgreSQL (trừ khi dùng --existing), trích xuất snapshot theo ngày giờ Việt Nam. `pipeline/transport.py` phát lại mẫu công tơ qua MQTT QoS 1, chuyển tiếp gói vào Kafka và đối chiếu số dòng, SHA256.
3. `run.py` ghi Bronze trong thư mục tạm theo partition. Mỗi bộ dữ liệu được xử lý độc lập.
4. `pipeline/spark_meter.py` xếp hạng sự kiện, chọn một hàng theo khóa và phát hiện xung đột. `pipeline/transform.py` + `sql/transform.sql` dùng DuckDB để chuẩn hóa, kiểm tra biên ngày, tính điện đầu vào, tổng các phiên và điện nội bộ, ghi Silver Parquet và Gold.
5. `pipeline/storage.py::mirror` tải tệp từ phân vùng sang RustFS thông qua boto3 (S3 path-style). Không dùng Spark đọc trực tiếp S3. Sau đó publish kết quả vào warehouse; lần chạy lại thay các hàng đúng ngày/kịch bản, không nhân đôi khóa fact.
6. `full.py` dựng dữ liệu tài chính giả lập và chạy dbt. Các view mart phục vụ báo cáo năng lượng, tài chính, chỉ số mạng lưới, chi phí và hàng đợi rà soát.
7. dbt build tạo mô hình và chạy tests; khi bước kiểm thử thành công, publish HTML, CSV, alerts và metrics. Prometheus thu metrics từ exporter; Grafana trình bày trạng thái.
8. Airflow chắp nối ba bước ingest → model → publish. Nếu chạy bù/ghi dữ liệu, tránh chạy song song với DAG.

## Hai luồng CDC

- Outbox: trigger cùng transaction với phiên sạc, worker đẩy thay đổi xuống `voltgo.sessions.v1`. Có thể phát lại sau sự cố; consumer tương lai cần dùng change_id để xử lý trùng.
- Debezium: logical replication của PostgreSQL, ghi `voltgo.wal.csms.charging_sessions` với before/after/op. Độc lập với outbox. Demo trên Windows đã đọc snapshot đầu (op=r), connector và task RUNNING.
- Cả hai luồng phục vụ nghiên cứu tích hợp thay đổi; **pipeline đối soát hiện đọc snapshot từ PostgreSQL**, chưa dùng consumer CDC để cập nhật incremental mart.

## Trade-offs

| Công cụ | Lý do dùng trong lab | Giới hạn hiện tại |
|---|---|---|
| MQTT + Kafka | Tách giao tiếp thiết bị và pipeline; buffer/replay | Phát lại batch hữu hạn, Kafka một node |
| Spark + DuckDB | Trải nghiệm dedup với Spark và biến đổi SQL nhanh trên máy cá nhân | Spark local; chưa đo khả năng scale cluster |
| RustFS | Lưu object tương thích S3, kiểm thử cách tổ chức partition | Bản sao lake cục bộ; không phải triển khai AWS S3 |
| PostgreSQL + dbt | Kho quan hệ, khóa fact, model và kiểm thử logic nghiệp vụ | Nguồn/kho/tài chính chung server lab |
| Airflow | Lịch, dependency, retry và giám sát công việc | SQLite, SequentialExecutor |
| Prometheus + Grafana | Quan sát kết quả lần chạy gần nhất | Không thay thế monitoring toàn bộ cluster |

## Đối soát

Điện chênh lệch = điện đầu vào − điện sạc xe − điện nội bộ. Tỷ lệ so với đầu vào, chỉ cảnh báo khi trên 5%; dữ liệu thiếu không được thay bằng số 0. Công tơ reset và phiên qua đêm cần rà soát thêm.

Hóa đơn dự kiến = kWh × đơn giá × (1 − chiết khấu). Số cần thu = hóa đơn − credit. Số đã thu = các lần CHARGE thành công − REFUND thành công. Số về ngân hàng kỳ vọng = đã thu − phí. Phân biệt sai lệch hóa đơn, thiếu tiền thu, sai lệch settlement; không đếm mỗi lần retry như một giao dịch mới.

## Hướng cải tiến

CDC consumer có checkpoint và dedup; source thật hoặc API; atomic publication/manifest; partitions có retention; Airflow metadata trên PostgreSQL, nhiều worker; security và secret manager; test phục hồi và benchmark quy mô; kết nối BI thật. Chưa tuyên bố các phần này đã xây xong.
