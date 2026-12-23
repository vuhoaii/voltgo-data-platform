# Vận hành VoltGo

## 1. Điều phối

CHAY_FULL.cmd tạo báo cáo mẫu ba ngày. BAT_DIEU_PHOI.cmd dành cho bước sau đó. Airflow sử dụng SQLite và SequentialExecutor trong lab. DAG voltgo_daily có 3 tác vụ nối tiếp. replay_and_reconcile phát lại cảm biến, xử lý đối soát và ghi kho. build_and_test_marts sinh dữ liệu tài chính và chạy dbt. publish_reports đọc mart sau khi kiểm thử qua, ghi hai báo cáo và metrics. Theo lịch 07h Việt Nam, ngày xử lý là ngày trước mốc kết thúc khoảng lịch. Tác vụ lỗi thử lại hai lần, cách nhau một phút. DAG tắt catchup nên cần chạy bù thủ công khi muốn bổ sung ngày cũ.

Không chạy song song CHAY_FULL, lịch Airflow và schedule_daily.py trên cùng thư mục. schedule_daily.py chỉ là phương án thay thế nhẹ cho phần điện năng. Sau khi bật Airflow, tạm dừng DAG trước khi thay đổi các tệp mẫu. Thư mục output phản ánh lần xuất gần nhất, dữ liệu lịch sử vẫn nằm trong PostgreSQL và lake. File run.log ghi bước nạp. Log dbt hiện trên terminal và Airflow.

## 2. Kiểm tra dịch vụ

```powershell
docker compose -f compose.yaml -f compose.full.yaml ps
docker compose -f compose.yaml -f compose.full.yaml logs --tail 60 kafka minio mqtt airflow
docker compose exec db psql -U voltgo -d voltgo -c "select * from mart.network_daily order by 1,2"
docker compose exec db psql -U voltgo -d voltgo -c "select financial_status,count(*) from mart.payment_reconciliation group by 1"
docker compose -f compose.yaml -f compose.full.yaml exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:9092 --list
```

Grafana có dashboard VoltGo với 6 thẻ. Prometheus lấy số liệu mỗi 15 giây. voltgo_success bằng 1 khi hoàn thành, 0 khi chờ hoặc đang chạy, -1 khi lỗi. Bộ mẫu gồm cả dữ liệu cố tình thiếu nên quy tắc thiếu dữ liệu có thể báo động như dự kiến. Tệp output/alerts.json chứa cả ngoại lệ điện và tiền. Để tự bật thông báo Telegram, đặt VOLTGO_NOTIFY=1 và điền hai biến TELEGRAM trong .env của riêng mình rồi tạo lại dịch vụ tương ứng. Mặc định không gửi. Mỗi lần xuất có thể gửi thông báo mới, kể cả khi chạy lại.

## 3. Nguồn và thay đổi

Máy đo là JSONL ngày chứa mốc UTC+7. Mỗi gói MQTT và Kafka có tối đa 120 dòng. Producer dùng một partition cho phát lại phòng lab. Consumer đọc từ offset đánh dấu của lần chạy, kiểm tra số dòng và SHA-256 trước khi ghi Bronze. Tệp transport.json ghi bằng chứng của lần chạy. Đây là phát lại theo lô hữu hạn. Chưa phải luồng thiết bị hoạt động liên tục. JSONL thô có thể được tạo lại từ generate.py.

Đối với phiên sạc, PostgreSQL lưu một bản ghi outbox cho mỗi INSERT, UPDATE hoặc DELETE thực sự. Worker chuyển các thay đổi chưa được xác nhận sang topic voltgo.sessions.v1. Hệ thống đọc snapshot CSMS theo ngày để tính báo cáo. Luồng CDC dành cho theo dõi thay đổi và tích hợp về sau. Nếu Kafka đã nhận mà giao dịch đánh dấu bị gián đoạn thì lần chạy sau có thể phát lại. Consumer hạ nguồn cần loại trùng theo change_id. Để quan sát, sửa một phiên lab rồi chạy lại ngày đó với --existing. Không sửa dữ liệu thật.

Debezium là tùy chọn bổ sung, tách khỏi luồng outbox. Chạy BAT_CDC_WAL.cmd sau CHAY_FULL. PostgreSQL lab đã bật wal_level=logical. Connect tạo publication voltgo_pub và slot voltgo_sessions, ghi topic voltgo.wal.csms.charging_sessions. Không cộng gộp hai nguồn thay đổi. Dừng Connect lâu có thể làm slot mất hiệu lực khi vượt giới hạn WAL 512 MB. Theo dõi bằng truy vấn dưới và khởi tạo lại snapshot nếu cần trong lab.

```sql
SELECT slot_name,active,wal_status,restart_lsn FROM pg_replication_slots;
SELECT operation, count(*), count(delivered_at) AS sent
FROM csms.session_outbox GROUP BY operation;
```

## 4. Kiểm soát và phục hồi

- Trong Docker, nếu thiếu RAM, dừng Airflow và giám sát trước. Có thể chạy bản Full bỏ Spark bằng lệnh dưới, hoặc dùng CHAY_LOCAL.cmd.
- Nếu báo lỗi cổng đã dùng, đổi phần cổng bên trái trong ánh xạ của Compose và cập nhật kết nối trên máy. Các dịch vụ bên trong dùng tên DNS Docker.
- Nếu file Excel bị khóa, đóng file trước khi chạy lại. Nếu Docker không tải được image, kiểm tra mạng và chạy lại bước build. Bản Full cài PySpark nên lần tạo image đầu tiên cần tải nhiều dữ liệu.
- Kiểm tra file CSV trùng khóa, sai tiêu đề hoặc thiếu cột khi pipeline dừng. Thiếu file điện nội bộ được giữ lại thành MISSING_INTERNAL. Phiên qua đêm cần chỉ số từng khoảng và đang được gắn CHECK_SESSIONS.
- Lake được xử lý cục bộ, sau đó sao chép sang RustFS. Các phân vùng có cùng ngày và kịch bản được thay thế khi chạy lại. Không có giao dịch phân tán giữa file, PostgreSQL và RustFS. Nếu một bước lỗi, đối chiếu log và chạy lại toàn bộ ngày.
- Nếu nâng cấp từ V1, dừng Docker V1 trước vì có thể trùng cổng. Tên project mới là voltgo-full. DUNG_DICH_VU.cmd không xóa volume dữ liệu. Kafka đơn nút dành cho lab, lịch sử broker không được đảm bảo qua lần tạo lại container. Khôi phục bằng nguồn và snapshot đã lưu.

```powershell
docker compose -f compose.yaml -f compose.full.yaml run --rm full python full.py --no-spark --days 3
```

## 5. Bảo mật và phạm vi

Chỉ dùng mật khẩu demo trên máy riêng, không dùng lại trên dịch vụ công khai. sql/readonly.sql tạo role báo cáo không có quyền đăng nhập, cần cấp cho tài khoản riêng nếu có. Không đưa .env, token hoặc thông tin khách hàng lên Git. Các file mẫu là dữ liệu giả lập. Bộ mẫu không bao gồm thông tin định danh khách hàng. GitHub Actions kiểm thử Python và PostgreSQL lab, chạy dbt và kiểm tra cú pháp Compose khi đẩy lên repo. Chưa tự tạo repo hay phát hành ứng dụng ra bên ngoài.

## 6. Lỗi từng gặp trên Windows

- Docker trả về 403/401 khi kéo image MinIO: bản này dùng RustFS 1.1.0 trên GHCR. Tên service `minio` và biến `VOLTGO_MINIO_PASSWORD` được giữ để không đổi endpoint S3.
- Airflow báo stale PID: bản này dọn `airflow-webserver.pid` khi khởi động trong container đơn của lab. Nếu đang dùng bản cũ và Airflow đã dừng, dùng lệnh sau rồi khởi động lại; không xóa volume.

```powershell
docker compose -f compose.yaml -f compose.full.yaml run --rm --no-deps --entrypoint bash airflow -c "rm -f /opt/af-state/airflow-webserver.pid"
docker compose -f compose.yaml -f compose.full.yaml up -d --no-deps airflow
```
- Debezium trả 404 khi kiểm tra status ngay sau HTTP 201: bản này chờ và thử lại lỗi tạm thời thay vì dừng ngay. Kiểm tra connector và task RUNNING cùng dữ liệu trong Kafka trước khi kết luận.
- Không dùng `docker compose down -v` nếu còn cần các volume. Dùng `docker compose stop` (kèm các file Compose đã bật) để dừng khi không thực hành.
